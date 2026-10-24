OS Course Notes - Unit 4 - Page 1
# Deadlocks

## Definition
A deadlock is a situation where a set of processes are blocked because each process holds a resource and waits for another resource held by some other process in the set. None of them can proceed.

## Necessary Conditions (Coffman Conditions)
A deadlock can arise only if four conditions hold simultaneously: Mutual Exclusion (at least one resource is non-sharable), Hold and Wait (a process holds at least one resource while waiting for others), No Preemption (resources cannot be forcibly taken away) and Circular Wait (a circular chain of processes exists where each waits for a resource held by the next).

## Resource Allocation Graph
A resource-allocation graph (RAG) has process nodes and resource nodes. A request edge goes from a process to a resource and an assignment edge goes from a resource to a process. If the graph has no cycle there is no deadlock. If there is a cycle and every resource has a single instance, there is a deadlock. If resources have several instances, a cycle means deadlock is possible but not certain.

OS Course Notes - Unit 4 - Page 2
## Methods for Handling Deadlocks
There are four approaches: deadlock prevention, deadlock avoidance, deadlock detection and recovery, and ignoring the problem (the ostrich algorithm used by most general-purpose operating systems including Linux and Windows).

## Deadlock Prevention
Prevention makes sure at least one of the four necessary conditions can never hold. Hold and wait can be broken by requesting all resources at once. No preemption can be broken by taking resources away from a waiting process. Circular wait can be broken by imposing a total ordering of resource types and requiring processes to request resources in increasing order. Mutual exclusion usually cannot be denied because some resources are inherently non-sharable.

## Deadlock Avoidance and Safe State
Avoidance requires advance information about the maximum resources each process may request. The system is in a safe state if there exists a safe sequence of all processes such that each process's remaining needs can be satisfied by currently available resources plus resources held by all earlier processes. A safe state is never deadlocked. An unsafe state may lead to deadlock but is not necessarily a deadlock.

OS Course Notes - Unit 4 - Page 3
## Banker's Algorithm
The Banker's algorithm is used for deadlock avoidance with multiple instances of each resource type. It uses the data structures Available, Max, Allocation and Need, where Need = Max - Allocation. The safety algorithm sets Work = Available and Finish[i] = false, then repeatedly finds a process with Finish[i] == false and Need[i] <= Work, sets Work = Work + Allocation[i] and Finish[i] = true. If all Finish values become true the system is safe. The resource-request algorithm pretends to grant a request and runs the safety algorithm; the request is granted only if the resulting state is safe. Its time complexity is O(m * n^2) for m resource types and n processes.

## Deadlock Detection and Recovery
For single-instance resources, detection looks for a cycle in the wait-for graph. For multiple instances, a detection algorithm similar to the safety algorithm is used. Recovery options are process termination (abort all deadlocked processes or abort one at a time until the cycle is broken) and resource preemption, which involves selecting a victim, rollback and avoiding starvation of the same victim.

## Deadlock vs Starvation
In a deadlock processes wait for each other in a cycle and none can proceed. In starvation a process waits indefinitely because others keep being preferred, but the system as a whole keeps making progress.
