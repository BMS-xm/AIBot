import asyncio
import aiohttp
from openai import AsyncOpenAI
import datetime as dt
from secrets import BOT_TOKEN, AI_TOKEN

bot_url = 'https://api.telegram.org/bot'
ai_url = "https://foundation-models.api.cloud.ru/v1"
timeout = 60

client = AsyncOpenAI(
    api_key = AI_TOKEN,
    base_url = ai_url
)

async def chat_completion(chat, text):
    try:
        response = await client.chat.completions.create(
            model="openai/gpt-oss-120b",
            max_tokens=5000,
            temperature=1,
            presence_penalty=0,
            top_p=1,
            messages=[{"role": "user", "content": text}]
            )
        answer = response.choices[0].message.content
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f'{bot_url}{BOT_TOKEN}/sendMessage?chat_id={chat}&text={answer}'
                ):
                pass            
    except BaseException as e:
        with open('chat_log.txt', 'a') as f:
            f.write(f'{dt.datetime.now().strftime("%Y-%b-%d %H:%M:%S")} {e} chat_id: {chat}\n')
     

async def main():
    offset = -2
    while True:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f'{bot_url}{BOT_TOKEN}/getUpdates?offset={offset + 1}&timeout={timeout}'
                    ) as response:
                    updates = await response.json()
                    if updates['result']:
                        tasks = []
                        for update in updates['result']:
                            offset = update['update_id']
                            if 'message' in update:
                                chat = update['message']['from']['id']
                                text = update['message']['text']
                                tasks.append(chat_completion(chat, text))
                        await asyncio.gather(*tasks)
        except BaseException as e:
            with open('log.txt', 'a') as f:
                f.write(f'{dt.datetime.now().strftime("%Y-%b-%d %H:%M:%S")} {e}\n')
            await asyncio.sleep(300)

asyncio.run(main())
