OS Course Notes - Unit 3 - Page 1
# Process Synchronization

## Race Condition
A race condition occurs when several processes access and manipulate shared data concurrently and the final result depends on the particular order in which the accesses take place. For example, two threads executing counter++ can lose an update because the increment is really load, add, store.

## Critical Section Problem
The critical section is the part of code where a process accesses shared data. A solution to the critical-section problem must satisfy three requirements: Mutual Exclusion (only one process in its critical section at a time), Progress (if no process is in the critical section, the choice of the next one cannot be postponed indefinitely and only processes not in their remainder section take part), and Bounded Waiting (there is a limit on how many times others can enter before a waiting process is allowed in).

## Peterson's Solution
Peterson's solution is a classic software solution for two processes. It uses a shared variable turn and a boolean array flag[2]. Process i sets flag[i] = true and turn = j, then waits while flag[j] && turn == j. It satisfies mutual exclusion, progress and bounded waiting, but may fail on modern architectures that reorder memory operations unless memory barriers are used.

OS Course Notes - Unit 3 - Page 2
## Hardware Support
Modern hardware provides atomic instructions such as test_and_set() and compare_and_swap() (CAS). These execute atomically and can be used to build locks. A spinlock is a lock where a waiting process loops (busy waits) checking the lock; spinlocks are useful on multiprocessors when locks are held for a short time because no context switch is needed.

## Mutex Locks
A mutex lock protects a critical section with acquire() and release(). A process must acquire the lock before entering and release it on exit. Only the thread that acquired a mutex should release it.

## Semaphores
A semaphore S is an integer variable accessed only through two atomic operations: wait() (also called P or down) and signal() (also called V or up). wait(S) decrements S and blocks the process if S becomes negative; signal(S) increments S and wakes up a blocked process if any. A counting semaphore can take any non-negative range of values and controls access to a resource with multiple instances. A binary semaphore only takes 0 and 1 and behaves like a mutex. Semaphores implemented with a waiting queue avoid busy waiting.

## Mutex vs Semaphore
A mutex is a locking mechanism with ownership: the thread that locks it must unlock it. A semaphore is a signalling mechanism without ownership: one thread can call wait and a different thread can call signal. A counting semaphore allows several threads into a resource pool at the same time, while a mutex allows only one.

OS Course Notes - Unit 3 - Page 3
## Classic Problems
The Bounded-Buffer (Producer-Consumer) problem uses three semaphores: mutex initialized to 1, empty initialized to n and full initialized to 0. The producer does wait(empty), wait(mutex), adds an item, signal(mutex), signal(full). The consumer does wait(full), wait(mutex), removes an item, signal(mutex), signal(empty).

The Readers-Writers problem allows many readers to read at the same time but writers need exclusive access. The first readers-writers problem gives preference to readers and may starve writers.

The Dining-Philosophers problem has five philosophers and five chopsticks. If every philosopher picks up the left chopstick at the same time, deadlock occurs. Remedies include allowing at most four philosophers at the table, picking up both chopsticks only if both are available, or an asymmetric solution where odd philosophers pick up the left first and even philosophers the right first.

## Monitors
A monitor is a high-level synchronization construct where only one process can be active inside the monitor at a time. Condition variables with wait() and signal() operations let processes wait inside a monitor for a condition to become true.
