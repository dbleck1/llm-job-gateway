# ADR-0001: <Documents are the unit of work>

## Status
Accepted

## Context
The intial job class requires a job status which will be pushed throughout the workflow of the project. This status allows the system to know whether a jobs status (QUEUED,RUNNING, SUCCEEDED, FAILED). If a job fails and has not reached its maximum amount of attempts, then it can run again. However, this status is dependent on the success of each document within job not on just job itself. If a job fails, the whole job is repeated wasting tokens. So, rather than having jobstatus determine the status of a job and whether it can be reattempted, it is more beneficial for documents to determine this.

## Decision
status, attempts, usage, and errors now live on the document. The job status is deteremined by all docs where until it has a finished status (failed, succeeded, partial) it will continue to run. The job status will reach a final status once all docs have received either a succeeded docstatus or failed. Example: when 1 of 5 docs fails, all the docs statuses will be read on jobs, the job will return a status of partial completion and the successful and failed doc are returned to the client on job. 
## Alternatives considered
I decided to not seperate documents from its output, so the output lives in the document class. While it is more readable to seperate these two entities and seperation avoids providing the user with their intial input, I decided to put everything on documents. I decided to this because it allows errors to live on the document that failed making attempts and tokens used easier to track. Otherwise DocResults would have to point back to Documents to keep track of these errors.
## Consequences
Partial status is the main benefit, but now the dispatcher picks documents instead of jobs same with the api, the documentation also becomes harder to follow.