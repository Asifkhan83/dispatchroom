import asyncio
import time

import httpx

from dispatchroom.errors import StopError
from dispatchroom.plan import PlanEntry
from dispatchroom.send import NOT_RUNNING, Settings, check_address, check_recipient
from dispatchroom.send import headers_for, message_for, read_sent


class EntryResult:
    def __init__(self, to: str, id: str, problem: str) -> None:
        self.to = to
        self.id = id
        self.problem = problem


def send_one_by_one(client: httpx.Client, settings: Settings, entries: list[PlanEntry], latency: float) -> list[EntryResult]:
    check_address(settings.url)
    results: list[EntryResult] = []
    for entry in entries:
        time.sleep(latency)
        try:
            check_recipient(entry.to)
            message = message_for(entry.to, entry.subject, entry.text)
            try:
                response = client.post(settings.url + "/emails", json=message, headers=headers_for(settings))
            except httpx.ConnectError:
                raise StopError(NOT_RUNNING)
            results = results + [EntryResult(entry.to, read_sent(response).id, "")]
        except StopError as error:
            results = results + [EntryResult(entry.to, "", str(error))]
    return results


async def send_at_once(client: httpx.AsyncClient, settings: Settings, entries: list[PlanEntry], latency: float, at_once: int) -> list[EntryResult]:
    # Send with a limit on how many at once.
    check_address(settings.url)
    gate = asyncio.Semaphore(at_once)

    async def send_entry(entry: PlanEntry) -> EntryResult:
        async with gate:
            await asyncio.sleep(latency)
            try:
                check_recipient(entry.to)
                message = message_for(entry.to, entry.subject, entry.text)
                try:
                    response = await client.post(settings.url + "/emails", json=message, headers=headers_for(settings))
                except httpx.ConnectError:
                    raise StopError(NOT_RUNNING)
                return EntryResult(entry.to, read_sent(response).id, "")
            except StopError as error:
                return EntryResult(entry.to, "", str(error))

    # gather gives the results back in the order of the entries.
    return list(await asyncio.gather(*[send_entry(entry) for entry in entries]))


async def send_at_once_new_client(settings: Settings, entries: list[PlanEntry], latency: float, at_once: int) -> list[EntryResult]:
    async with httpx.AsyncClient() as client:
        return await send_at_once(client, settings, entries, latency, at_once)
