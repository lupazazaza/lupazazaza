# Operation Dawn: The Access Log

**CSCTF 2026 · Web · 120 points** · script: [recover.py](recover.py)

## The task

An attacker read a secret from a database and never caused an error page. All we have is the web server's access log, which also records how long each request took (`rt=`).

## Finding the attacker

Most of the odd traffic is noise from public scanners. One address stands out: 2,666 requests to the same endpoint, each asking a tiny question:

```sql
unit=43' AND IF(SUBSTR(token,N,1)='X',SLEEP(2),0)-- -
```

"Is letter number N equal to X? If yes, wait two seconds." This is a time-based blind SQL injection. The page always looks the same and always returns 200, so the answer is only in the delay.

## Reading the answers

The log kept the delays, so the attacker's results can be read back:

1. Decode each URL and take out the position and the letter.
2. Keep the requests that took about two seconds. There were 41.
3. Sort them by position. The requests ran in parallel, so the order in the log is mixed.

A good result has exactly one hit for every position and no gaps. Positions 1 to 41 were all there, and together they formed the flag.

## The lesson

A 200 status does not mean nothing leaked. Response times in the log are worth keeping: they are how an administrator could see this attack, and exactly what it took.
