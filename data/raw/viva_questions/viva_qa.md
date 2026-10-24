# OS Viva Questions

## Viva: Basics
Q: What is an operating system? A: An operating system is system software that manages hardware resources and provides services to programs. It acts as an intermediary between the user and the hardware, acting as a resource allocator and a control program.
Q: What is a system call? A: A system call is the programmatic interface through which a user program requests a service from the kernel, such as fork(), read() or write(). It causes a switch from user mode to kernel mode.
Q: What is the difference between user mode and kernel mode? A: The mode bit distinguishes them. Privileged instructions can run only in kernel mode; a system call or interrupt switches the CPU to kernel mode.
Q: What is a kernel? Monolithic vs microkernel? A: The kernel is the core of the OS that always runs. A monolithic kernel runs all services in kernel space for speed (Linux). A microkernel keeps only minimal services (IPC, scheduling, basic memory) in the kernel and runs others in user space, which improves reliability but adds message-passing overhead.

## Viva: Processes and Scheduling
Q: What is a zombie process? A: A process that has finished execution but still has an entry in the process table because the parent has not read its exit status with wait().
Q: What is starvation and how is it solved? A: Starvation is when a process waits indefinitely because other processes are always preferred. It is solved by aging, which increases the priority of waiting processes over time.
Q: What is the convoy effect? A: In FCFS scheduling, many short processes wait behind one long process, lowering CPU and device utilization.
Q: What is dispatch latency? A: The time taken by the dispatcher to stop one process and start another.

## Viva: Synchronization and Deadlock
Q: What is busy waiting? A: A process continuously loops checking a condition instead of blocking; spinlocks use busy waiting.
Q: What is priority inversion? A: A high-priority process waits for a lock held by a low-priority process, which is preempted by a medium-priority process. It is solved with the priority-inheritance protocol, where the low-priority holder temporarily inherits the higher priority.
Q: Is a safe state the same as a deadlock-free state? A: Every safe state is deadlock-free, but not every unsafe state is a deadlock; an unsafe state only may lead to deadlock.

## Viva: Memory
Q: What is Belady's anomaly? A: For FIFO page replacement, increasing the number of frames can increase the number of page faults.
Q: What is a TLB? A: A Translation Lookaside Buffer is a fast associative cache of page-table entries that speeds up address translation.
Q: What is thrashing? A: Excessive paging where the system spends more time swapping pages than executing processes.
Q: What is swapping? A: Moving an entire process temporarily from main memory to a backing store and later bringing it back for continued execution.
