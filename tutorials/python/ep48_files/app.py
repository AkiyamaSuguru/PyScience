import asyncio


async def main():
    await asyncio.sleep(0.1)
    print("做完了")


asyncio.run(main())
