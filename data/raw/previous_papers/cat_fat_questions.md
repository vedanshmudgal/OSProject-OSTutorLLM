# VIT BCSE303L Operating Systems FAT November 2024 Questions

## About these papers
This file contains the previous year question (PYQ) papers of the VIT FAT exam held in November 2024, Slot B1+TB1 and Slot B2+TB2. Each exam question is listed with its paper slot, question number and marks.

## PYQ: OS Structures and Kernels
FAT Nov 2024 (Slot B1+TB1) Q1a (5 marks). Compare and contrast clustered systems with multiprocessor systems. Further analyse the requirements of two machines within a cluster to collaborate effectively to deliver a highly available system.
FAT Nov 2024 (Slot B1+TB1) Q1b (5 marks). Evaluate the main advantage of the microkernel approach to system design. Furthermore, analyse how user programs and system services interact within a microkernel architecture. Finally, assess the disadvantages associated with using the microkernel approach.
FAT Nov 2024 (Slot B2+TB2) Q1 (10 marks). Considering the diverse architectures of operating systems, analyse the common structural elements they share. How do these commonalities impact the efficiency and functionality of various operating systems, and what might this suggest about the future development of OS design?
FAT Nov 2024 (Slot B2+TB2) Q2 (10 marks). Evaluate the use of monolithic kernels in real-time scenarios compared to microkernels. Discuss specific situations where a monolithic kernel may be preferred and critically assess its advantages over microkernels. Explore the mechanisms of interaction between user programs and system services in a monolithic architecture, and the potential disadvantages of this approach. How might these factors influence the choice of kernel design in modern operating systems?

## PYQ: Processes and Threads
FAT Nov 2024 (Slot B1+TB1) Q2a (4 marks). Including the initial parent process, how many processes are created by the following program? Justify your answer. Program: if (fork()) { if (!fork()) { fork(); printf("1 "); } else { printf("2 "); } } else { printf("3 "); } printf("4 "); return 0;
FAT Nov 2024 (Slot B1+TB1) Q2b (6 marks). Differentiate user-level threads and kernel-level threads. Evaluate the scenario in which one type of thread is more advantageous than the other.

## PYQ: CPU Scheduling
FAT Nov 2024 (Slot B1+TB1) Q3a (10 marks). Schedule six processes P1 to P6 using Round Robin with a time quantum of 3 and Shortest Remaining Time First (SRTF). Compute the average waiting time and average turnaround time and draw the Gantt chart for both. Known values: P1 arrival 5 burst 5, P2 burst 6, P3 burst 7, P6 arrival 6 (other values unclear in the scanned paper).
FAT Nov 2024 (Slot B1+TB1) Q3b (10 marks, OR option). Compute the average waiting time and average turnaround time for five processes using preemptive priority scheduling (higher number means higher priority) and SRTF, and draw the Gantt chart. Processes: P1 arrival 0 burst 4 priority 2, P2 arrival 1 burst 3 priority 3, P3 arrival 2 burst 1 priority 4, P4 arrival 3 burst 5 priority 5, P5 arrival 4 priority 5 (burst time unclear in the scanned paper).
FAT Nov 2024 (Slot B2+TB2) Q3 (10 marks). Apply SJF, Priority (greatest number is highest priority) and Round Robin with a time quantum of 3 ms to the processes P1 arrival 0 burst 8 priority 3, P2 arrival 1 burst 7 priority 2, P3 arrival 4 burst 5 priority 1, P4 arrival 7 burst 3 priority 4. Identify which algorithm gives the lowest average response time, average waiting time and average turnaround time.

## PYQ: Deadlocks and Banker's Algorithm
FAT Nov 2024 (Slot B1+TB1) Q4 (10 marks). Analyse a system snapshot with five processes P0 to P4 and four resource types using the Banker's algorithm. Find the Need matrix, check whether the system is in a safe state and give the safe sequence, and check whether a request from P1 for (0,4,2,0) can be granted immediately. (Some matrix values are unclear in the scanned paper.)
FAT Nov 2024 (Slot B2+TB2) Q4 (10 marks). Three resources A, B and C and four processes P0 to P3. Allocation: P0 1 0 1, P1 2 1 2, P2 3 0 0, P3 1 0 1. Max: P0 2 1 1, P1 5 4 4, P2 3 1 1, P3 1 1 1. Available: 2 1 1. Check whether the system is in a safe state and describe how you will recover the system from deadlock.

## PYQ: Process Synchronization
FAT Nov 2024 (Slot B1+TB1) Q5a (10 marks). An online ticket booking system has checkers who only check seat availability and bookers who book or cancel tickets. While a user is booking or cancelling, no one may check availability, but many checkers may check at the same time when no one is booking. Analyse the need for process synchronization and write a pseudocode solution that keeps data consistent while allowing efficient access (a readers-writers problem).
FAT Nov 2024 (Slot B1+TB1) Q5b (10 marks, OR option). A library study room has five desks and five lamps, and a student must acquire both a desk and a lamp to study, then release both when finished. Develop a solution that lets all students use the room efficiently while avoiding deadlock and starvation.
FAT Nov 2024 (Slot B1+TB1) Q6a (3 marks). A counting semaphore S is initially 7. Find its final value after 20 P (wait) operations and 15 V (signal) operations.
FAT Nov 2024 (Slot B1+TB1) Q6b (7 marks). Processes P1 and P2 share Boolean variables S1 and S2 with random initial values. P1 uses: while (S1 == S2); critical section; S1 = S2. P2 uses: while (S1 != S2); critical section; S1 != S2. Assess whether these methods satisfy the critical-section requirements of mutual exclusion, progress and bounded waiting. (Some operators are unclear in the scanned paper.)
FAT Nov 2024 (Slot B2+TB2) Q5 (10 marks). Analyse the potential race condition in a banking system where several users (you, your father and the banker) access the account balance at the same time through deposit and withdraw functions. Explain how inconsistencies arise, evaluate strategies to prevent race conditions, and propose a robust solution that balances performance and data integrity.

## PYQ: Memory Management and Paging
FAT Nov 2024 (Slot B1+TB1) Q7a (7 marks). A system uses multilevel paging with a page size of 1 GB, byte-addressable memory, a 72-bit virtual address and a 4-byte page table entry. Determine the number of page table levels needed and give the breakdown of the physical and virtual address.
FAT Nov 2024 (Slot B1+TB1) Q7b (3 marks). Differentiate external and internal fragmentation in contiguous memory allocation.
FAT Nov 2024 (Slot B1+TB1) Q8a (4 marks). Find the effective memory access time for a three-level paging scheme with a TLB, with no page faults, a TLB search time of 20 ns, a memory access time of 100 ns and a TLB hit ratio of 80 percent.
FAT Nov 2024 (Slot B1+TB1) Q8b (6 marks). Six memory partitions of 100 MB, 170 MB, 40 MB, 205 MB, 300 MB and 185 MB, in that order. Processes need 200 MB, 15 MB, 185 MB, 75 MB, 175 MB and 80 MB, in that order. Show how first-fit, best-fit and worst-fit allocate them and identify any request that cannot be satisfied.
FAT Nov 2024 (Slot B2+TB2) Q6 (10 marks). Critically assess strategies for reducing internal and external fragmentation, evaluating paging, segmentation and dynamic memory allocation. Propose an integrated approach combining several strategies to optimise memory use and discuss the trade-offs.

## PYQ: Page Replacement
FAT Nov 2024 (Slot B2+TB2) Q7 (10 marks). For the reference string 5, 2, 4, 3, 5, 6, 7, 5, 3, 4, 5, 6, 4, 3, 7, 5, 6, 3, 0, 1, find the number of page faults and replacements for FIFO with 5 frames, LRU with 6 frames and Optimal with 5 frames. Discuss how each algorithm's design affects its performance.

## PYQ: Virtualization
FAT Nov 2024 (Slot B2+TB2) Q8 (10 marks). Explore the types of virtualization, such as hardware virtualization, operating system virtualization and paravirtualization. Analyse the benefits and challenges of each, their impact on system efficiency and resource management, and the scenarios where one type is better than the others, with real-world examples.

## PYQ: File Systems
FAT Nov 2024 (Slot B1+TB1) Q9 (10 marks). Describe the different file allocation methods used in operating systems, with the characteristics, advantages and limitations of each method.
FAT Nov 2024 (Slot B2+TB2) Q9a (10 marks). Investigate the types of directory structures used in file systems and analyse their advantages and disadvantages in efficiency, usability and scalability. Propose a scenario where a specific directory structure is most effective and justify your choice.
FAT Nov 2024 (Slot B2+TB2) Q9b (10 marks, OR option). Examine the file allocation methods and analyse their trade-offs in disk space efficiency, access speed and fragmentation. In what situations is one method preferred over the others?

## PYQ: Disk Scheduling
FAT Nov 2024 (Slot B1+TB1) Q10 (10 marks). Disk cylinders 0 to 199, current head position 55, previous request 35, pending queue 20, 15, 150, 90, 70, 30, 45, 170, 60, 195. Find the total head movement for FCFS, SSTF, SCAN, LOOK, C-SCAN and C-LOOK and sketch each.
FAT Nov 2024 (Slot B2+TB2) Q10a (10 marks). A disk has 200 tracks (0 to 199) with the head at track 150 and pending requests 120, 78, 90, 38, 160, 63, 198, 10, 75. Find the total tracks traversed for FCFS, SSTF, SCAN and C-SCAN and recommend an algorithm for high-traffic scenarios.

## PYQ: Protection and Security
FAT Nov 2024 (Slot B2+TB2) Q10b (10 marks, OR option). Explore capability-based systems for security and resource management. Analyse how capabilities differ from traditional access-control mechanisms, their advantages and disadvantages, when a capability-based approach is more beneficial, and the challenges of moving to it.