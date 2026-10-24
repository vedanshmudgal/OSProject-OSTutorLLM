OS Course Notes - Unit 6 - Page 1
# Virtual Memory

## Demand Paging
Virtual memory lets a process run even if it is not completely in memory. With demand paging a page is loaded into memory only when it is referenced. A valid-invalid bit in the page table marks whether the page is in memory. A lazy swapper never swaps a page in unless it is needed.

## Page Fault
A page fault occurs when a process accesses a page that is not in memory (invalid bit set). Handling steps: trap to the OS, check that the reference is valid, find a free frame, schedule a disk read to bring the page into the frame, update the page table and set the bit to valid, then restart the instruction that caused the fault. Effective access time with demand paging = (1 - p) * memory access time + p * page fault service time, where p is the page-fault rate.

## Copy-on-Write
Copy-on-write lets the parent and child share the same pages after fork(). A shared page is copied only when one of the processes writes to it. This makes fork() fast, especially when the child immediately calls exec().

OS Course Notes - Unit 6 - Page 2
## Page Replacement
When no free frame is available the OS must choose a victim page to replace. A modify (dirty) bit avoids writing back pages that were not changed.

FIFO replaces the oldest page in memory. It is simple but can suffer from Belady's anomaly, where increasing the number of frames increases the number of page faults. The reference string 1,2,3,4,1,2,5,1,2,3,4,5 gives 9 faults with 3 frames and 10 faults with 4 frames under FIFO.

Optimal (OPT or MIN) replaces the page that will not be used for the longest time in the future. It gives the lowest possible fault rate but needs future knowledge, so it is used only as a benchmark.

Least Recently Used (LRU) replaces the page that has not been used for the longest time. It is implemented with counters or a stack. LRU and OPT are stack algorithms and do not suffer from Belady's anomaly. LRU approximations include the reference bit, the second-chance (clock) algorithm and the enhanced second-chance algorithm using the reference and modify bits.

OS Course Notes - Unit 6 - Page 3
## Frame Allocation
Frames can be allocated equally or proportionally to process size. Global replacement lets a process take a frame from another process, while local replacement chooses only from the process's own frames.

## Thrashing
Thrashing happens when a process spends more time paging than executing because it does not have enough frames for its active pages. CPU utilization drops, the OS sees low utilization and increases the degree of multiprogramming, which makes thrashing worse. Thrashing can be controlled with the working-set model, which tracks the set of pages referenced in the last delta references and suspends a process if the total demand exceeds available frames, or with page-fault frequency (PFF) control, which gives more frames to a process whose fault rate is too high and takes frames away when it is too low.

## Locality of Reference
Programs tend to access a small set of pages (a locality) at any time and move from one locality to another. Demand paging works well because of locality.
