# Regular for: synchronous
numbers = [1, 2, 3]
for num in numbers:
    print(num)  # Outputs: 1 2 3 immediately

# Async for: but this wouldn't make sense here (numbers isn't async)
# You'd need an async generator instead
import asyncio

async def async_gen():
    for i in range(1, 4):
        await asyncio.sleep(0.5)  # Simulate async delay
        yield i

async def main():
    async for num in async_gen():
        print(num)  # Outputs: 1 (wait 0.5s) 2 (wait 0.5s) 3

asyncio.run(main())