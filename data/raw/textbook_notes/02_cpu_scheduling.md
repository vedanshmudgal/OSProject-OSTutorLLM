OS Course Notes - Unit 2 - Page 1
# CPU Scheduling

## Scheduling Criteria
CPU scheduling decides which process in the ready queue gets the CPU. The criteria are CPU utilization, throughput (processes completed per time unit), turnaround time (completion time minus arrival time), waiting time (turnaround time minus burst time) and response time (time from submission until the first response). We want to maximize utilization and throughput and minimize turnaround, waiting and response time.

## Preemptive vs Non-preemptive Scheduling
In non-preemptive scheduling a process keeps the CPU until it terminates or moves to the waiting state. In preemptive scheduling the OS can take the CPU away, for example when a timer interrupt fires or a higher-priority process arrives. The dispatcher gives control of the CPU to the selected process; the time it takes is dispatch latency.

## First-Come First-Served (FCFS)
FCFS runs processes in order of arrival using a FIFO queue. It is non-preemptive and simple, but suffers from the convoy effect: short processes wait behind one long CPU-bound process, which increases average waiting time.

OS Course Notes - Unit 2 - Page 2
## Shortest Job First (SJF)
SJF picks the process with the smallest next CPU burst. SJF is provably optimal for minimum average waiting time. Its preemptive version is Shortest Remaining Time First (SRTF). The difficulty is knowing the length of the next burst; it is predicted with exponential averaging: tau(n+1) = alpha * t(n) + (1 - alpha) * tau(n). SJF can cause starvation of long processes.

## Priority Scheduling
Each process has a priority and the CPU is given to the highest-priority process. It can be preemptive or non-preemptive. The main problem is starvation (indefinite blocking) of low-priority processes. The solution is aging: gradually increasing the priority of processes that wait for a long time.

## Round Robin (RR)
Round Robin is designed for time-sharing. Each process gets a small unit of CPU time called the time quantum (time slice), typically 10 to 100 ms. When the quantum expires the process is preempted and added to the tail of the ready queue. If the quantum is very large RR behaves like FCFS; if it is very small the context-switch overhead becomes too high. A rule of thumb is that 80 percent of CPU bursts should be shorter than the quantum. RR gives better response time than SJF but usually higher average turnaround time.

OS Course Notes - Unit 2 - Page 3
## Multilevel Queue and Multilevel Feedback Queue
A multilevel queue partitions the ready queue into several queues, for example foreground (interactive) and background (batch), each with its own algorithm. Processes are permanently assigned to one queue. A multilevel feedback queue (MLFQ) allows processes to move between queues: a process that uses too much CPU time is moved to a lower-priority queue, and a process that waits too long is moved up, which implements aging.

## Worked Example: Average Waiting Time
Processes P1, P2, P3 arrive at time 0 with burst times 24, 3 and 3 ms. With FCFS in order P1, P2, P3 the waiting times are 0, 24 and 27, so the average waiting time is 17 ms. With SJF the order is P2, P3, P1 and waiting times are 0, 3 and 6, so the average is 3 ms. This shows the convoy effect of FCFS.

## Linux CFS
The Linux Completely Fair Scheduler (CFS) does not use fixed time slices. It tracks the virtual runtime (vruntime) of each task and always runs the task with the smallest vruntime, stored in a red-black tree. Nice values change how fast vruntime grows, so higher-priority tasks accumulate vruntime more slowly.
