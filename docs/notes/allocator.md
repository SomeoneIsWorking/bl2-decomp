# Allocating memory

- Every allocation goes through one object, which `Allocator_Create` (`0x004050f0`) makes on first use. In the released
  game it is three objects around each other.
- Outermost is a tracker (`MemoryTracker_Construct`, `0x004e39c0`). It takes a lock of its own, makes each block larger to
  hold a header and a trailer, and walks a table of sizes to keep statistics. Nothing the player sees reads them.
- Inside it is a wrapper that takes a second lock (`LockedAllocator_*`), and inside that the pools (`PoolAllocator_*`),
  which hand out blocks by size from pages.
- The tracker's constructor is given the inner allocator, so a port can return that one in its place and leave the
  statistics out.
