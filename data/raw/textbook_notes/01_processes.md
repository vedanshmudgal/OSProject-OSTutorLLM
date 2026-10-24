OS Course Notes - Unit 1 - Page 1
# Processes and Threads

## Process Concept
A process is a program in execution. A program is a passive entity stored on disk, while a process is an active entity with a program counter, registers, stack, heap, data section and text section. Two processes may run the same program but are still separate processes with their own address spaces.

## Process States
A process moves through five states: New, Ready, Running, Waiting (Blocked) and Terminated. A process in the Ready state is waiting to be assigned the CPU. A Running process moves to Waiting when it requests I/O or waits for an event, and returns to Ready when the event completes. An interrupt or timer expiry moves a Running process back to Ready.

## Process Control Block (PCB)
The Process Control Block is the data structure the kernel keeps for every process. It stores the process state, process ID, program counter, CPU registers, CPU scheduling information (priority, queue pointers), memory-management information (base and limit registers, page tables), accounting information and I/O status information such as the list of open files.

OS Course Notes - Unit 1 - Page 2
## Context Switch
A context switch happens when the CPU switches from one process to another. The kernel saves the state of the old process in its PCB and loads the saved state of the new process. Context-switch time is pure overhead because no useful work is done during the switch. Its cost depends on hardware support, such as multiple register sets.

## Process Creation: fork and exec
In UNIX a new process is created with the fork() system call. fork() creates a child that is a copy of the parent's address space. fork() returns 0 in the child and the child's PID in the parent, and returns -1 on failure. The exec() family replaces the process memory with a new program. The parent can call wait() to block until a child terminates. A process that has terminated but whose parent has not yet called wait() is a zombie process. A child whose parent terminated without calling wait() is an orphan process; on Linux orphans are adopted by init (systemd), which periodically calls wait().

## Inter-Process Communication (IPC)
Cooperating processes need IPC. The two fundamental models are shared memory and message passing. Shared memory is faster because after setup no kernel involvement is needed, but processes must synchronize access themselves. Message passing is easier in distributed systems and uses send() and receive() operations. Pipes are a common IPC mechanism: ordinary (anonymous) pipes are unidirectional and need a parent-child relationship, while named pipes (FIFOs) can be used by unrelated processes.

OS Course Notes - Unit 1 - Page 3
## Threads
A thread is the basic unit of CPU utilization. It has its own thread ID, program counter, register set and stack, but shares the code section, data section, open files and signals with other threads of the same process. Benefits of multithreading are responsiveness, resource sharing, economy (creating a thread is cheaper than creating a process) and scalability on multicore systems.

## Multithreading Models
User threads are mapped to kernel threads using one of three models. Many-to-one maps many user threads to one kernel thread; one blocking call blocks the whole process and threads cannot run in parallel on multicore. One-to-one maps each user thread to a kernel thread; it gives more concurrency and is used by Linux and Windows, but creating many kernel threads has overhead. Many-to-many multiplexes many user threads onto a smaller or equal number of kernel threads.

## Process vs Thread
Processes are isolated and have separate address spaces, so creation and context switching are expensive. Threads within a process share memory, so communication is cheap but a bug in one thread can corrupt data used by others.
