What's the difference between a fault and a failure? What is a “load parameter”? 
a fault is just an error in your system. so realiabiliy is making your system work even when faults occur. the load parameter is the measuring factor to express how your system could deal with an increase in requests. 
Why report percentiles instead of averages?
avgs do not reflect accurately the time it takes a request to be processed, a more accurate way is using percentiles and the median. you can then more easily target those people who fall above th 50% mark to decrease their processing time.  

What three things make up maintainability?
evolvability, operability, simplicity

3 faults the gateway must tolerate and what each would do to a job failing to many times. this may be due to 
- the dead-letter queue is a tolerance for the rejection.
load parameters: 
- the fault in the dispatcher for a tenant already using all their alloted tokens. this will lead a rejection of the queued item
its load parameters: for example jobs per second, documents per second, tokens per second, number of tenants

which latency percentily you'll report in the readme, and why.
The latency percentile reported in the readme will be the jobs successful jobs request rate, 

Faults

too many requests

too many tokens used

disproportiante jobs to workers

job order


failure of service or client

repeated jobs
