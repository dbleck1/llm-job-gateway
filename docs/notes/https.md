| Endpoint | Situation | Status Code | Why |
| :--- | :--- | :--- | :--- |
| POST /jobs | Job created | 201 created | the request was successful and job was created |
| POST /jobs| Invalid body | 400 bad request | cannot process request because client sent bad data,missing ield, validation errors|
| POST /jobs | Missing Idempotency-Key | 404 not found|can't find the job due to missing param|
| POST /jobs| Same key sent twice | 409 conflict | the idempotency key has already been used for prev response|
| get/jobs/{id}| Unknown job ID | 404 not found| the job id does not exist |
| get /jobs/{id}/results| Job still running | 409 conflict or 422 unprocessable entity | job still in progress so the action can't occur |
| get /jobs/{id}/results | Job finished | 200 ok | completion success and results are shown|

1. What's the difference between a safe method and an idempotent one? 
safe method used for GETs,  it does not alter the servers state (read-only), idempotent is used for state alterations usually to not send the same data, it also means you can safely retry a failed network request without causing side effects. PUT for updating and DELETE are idempotent (if u delete a user 3 times it is gone after the first time), POST for creation is not indempotent sending a request 3 times will make 3 requests they can be the same

2. What does the Location header do? Why should an async job return 202?
A location http response header just says the url of new resource or where to find status of ongoing request. it serves as a way to point to the status of an endpoint completed or not.
async jobs should return 202 because it tells you that your request was recieved, but is still in processing.
3. When do you return 200, 201, 202 or 204? What's the difference between 409 and 422? 
below listed
An async job should return 202 because 
200: status ok shows connection and completion of task
201: confirms creation used in POST
202: accepted, works to show that the job has been accepted and is still being processed
204: No content: a succesful process of a reuest, but does not need to return any content
400: bad request, so like bad data sent, validation errors occured, missing field
404: not found occurs in get usually
409: conflict with the current state of the resource, like an already registered email or username
422: well formed but contains a semantic validation errors, so like pydantic validation or password must be 8 characters long
429: too many requests for rate-limiting to stop too many requests at a give time used to stop DDoS to protect an api