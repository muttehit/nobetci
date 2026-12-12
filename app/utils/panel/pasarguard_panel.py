import logging
from ssl import SSLError
from app.models.panel import Panel
import httpx
import asyncio
import random

from app.models.pg_node import PGNode
from app.notification.telegram import send_notification

logger = logging.getLogger(__name__)

async def get_token(panel_data: Panel) -> Panel | ValueError:
    if panel_data.api_key:
        panel_data.token = panel_data.api_key
        return panel_data
    
    payload = {
        "username": f"{panel_data.username}",
        "password": f"{panel_data.password}",
    }
    for attempt in range(20):
        for scheme in ["https","http"]:
            url = f"{scheme}://{panel_data.domain}/api/admin/token"
            try:
                async with httpx.AsyncClient(verify=False) as client:
                    response = await client.post(url, data=payload, timeout=5)
                    response.raise_for_status()
                json_obj = response.json()
                panel_data.token = json_obj["access_token"]
                return panel_data
            except httpx.HTTPStatusError:
                message = f"[{response.status_code}] {response.text}"
                await send_notification(message)
                logger.error(message)
                continue
            except SSLError:
                continue
            except Exception as error:
                message = f"An unexpected error occurred: {error}"
                await send_notification(message)
                logger.error(message)
                continue
        await asyncio.sleep(random.randint(2, 5) * attempt)
    message = (
        "Failed to get token after 20 attempts. Make sure the panel is running "
        + "and the username and password are correct."
    )
    await send_notification(message)
    logger.error(message)
    raise ValueError(message)

async def get_pg_nodes(panel_data: Panel) -> list[PGNode] | ValueError:
    for attempt in range(20):
        get_panel_token = await get_token(panel_data)
        if isinstance(get_panel_token, ValueError):
            raise get_panel_token
        token = get_panel_token.token
        headers = {
            "Authorization": f"Bearer {token}",
            "x-api-key": f"{token}"
        }
        all_nodes = []
        for scheme in ["https","http"]:
            url = f"{scheme}://{panel_data.domain}/api/nodes?status=connected"
            try:
                async with httpx.AsyncClient(verify=False) as client:
                    response = await client.get(url, headers=headers, timeout=10)
                    response.raise_for_status()
                user_inform = response.json()
                for node in user_inform["nodes"]:
                    all_nodes.append(
                        PGNode(
                            id=node["id"],
                            name=node["name"],
                            address=node["address"],
                            port=node['port'],
                            status=node["status"],
                            message=node["message"],
                        )
                    )
                return all_nodes
            except SSLError:
                continue
            except httpx.HTTPStatusError:
                message = f"[{response.status_code}] {response.text}"
                await send_notification(message)
                logger.error(message)
                continue
            except Exception as error:
                message = f"An unexpected error occurred: {error}"
                await send_notification(message)
                logger.error(message)
                print(message)
                continue
        await asyncio.sleep(random.randint(2, 5) * attempt)
    message = (
        "Failed to get nodes after 20 attempts. make sure the panel is running "
        + "and the username and password are correct."
    )
    await send_notification(message)
    logger.error(message)
    raise ValueError(message)


async def get_user(panel_data: Panel, username: str) -> int | ValueError:
    for attempt in range(20):
        get_panel_token = await get_token(panel_data)
        if isinstance(get_panel_token, ValueError):
            raise get_panel_token
        token = get_panel_token.token
        headers = {
            "Authorization": f"Bearer {token}",
            "x-api-key": f"{token}"
        }

        for scheme in ["https","http"]:
            url = f"{scheme}://{panel_data.domain}/api/user/by-id/{username}"
            try:
                async with httpx.AsyncClient(verify=False) as client:
                    response = await client.get(url, headers=headers, timeout=10)
                    response.raise_for_status()
                user_inform = response.json()
                return user_inform
            except SSLError:
                continue
            except httpx.HTTPStatusError:
                message = f"[{response.status_code}] {response.text}"
                await send_notification(message)
                logger.error(message)
                continue
            except Exception as error:
                message = f"An unexpected error occurred: {error}"
                await send_notification(message)
                logger.error(message)
                print(message)
                continue
        await asyncio.sleep(random.randint(2, 5) * attempt)
    message = (
        "Failed to get nodes after 20 attempts. make sure the panel is running "
        + "and the username and password are correct."
    )
    await send_notification(message)
    logger.error(message)
    raise ValueError(message)

