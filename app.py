import re
import aiohttp
from bs4 import BeautifulSoup

async def get_player_info(uid):
    urls = [
        f"https://ff.garena.com/api/player_info?uid={uid}&lang=en",
        f"https://ff.garena.com/player/{uid}"
    ]

    HEADERS = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json, text/plain, */*",
    }

    timeout = aiohttp.ClientTimeout(total=10)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        for url in urls:
            try:
                async with session.get(url, headers=HEADERS) as res:
                    if res.status != 200:
                        continue

                    try:
                        data = await res.json()
                        if "nickname" in data:
                            return {
                                "nickname": data.get("nickname", "Unknown"),
                                "region": data.get("region", "Unknown")
                            }
                    except:
                        pass

                    html = await res.text()
                    soup = BeautifulSoup(html, "html.parser")

                    nickname = soup.text.strip().split("\n")[0]
                    return {"nickname": nickname, "region": "Unknown"}

            except:
                continue

    return {"nickname": "NA", "region": "NA"}


async def handler(request):
    uid = request.query.get("uid")

    if not uid or not re.match(r"^\d+$", uid):
        return {
            "status": 400,
            "msg": "Invalid UID"
        }

    api_url = f"https://ff.garena.com/api/antihack/check_banned?lang=en&uid={uid}"

    try:
        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(api_url) as response:
                data = await response.json()
    except:
        return {"status": 500, "msg": "Garena API error"}

    player = await get_player_info(uid)

    return {
        "credit": "PRITAM",
        "uid": uid,
        "nickname": player["nickname"],
        "region": player["region"],
        "is_banned": data.get("data", {}).get("is_banned", 0),
        "period": data.get("data", {}).get("period", 0)
      }
