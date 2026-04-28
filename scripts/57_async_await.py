import asyncio

async def fetch_data(name, delay):
    print(f"Fetching {name}...")
    await asyncio.sleep(delay)
    print(f"{name} ready")
    return f"{name}_data"

async def main():
    results = await asyncio.gather(
        fetch_data("users", 1),
        fetch_data("posts", 0.5),
        fetch_data("comments", 1.5),
    )
    print(results)

asyncio.run(main())
