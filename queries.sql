-- 1. Which tickets are still open? Filter, sort and limit.
SELECT id, issue, hours FROM tickets WHERE status='open' ORDER BY hours DESC LIMIT 3;
-- 2. Which types of issue have occurred?
SELECT DISTINCT issue FROM tickets ORDER BY issue;
-- 3. Which customers have open issues?
SELECT c.name, t.issue FROM customers c JOIN tickets t ON c.id=t.customer WHERE t.status='open';
-- 4. Include customers with no tickets. What happens if you use COUNT(*)?
SELECT c.name, COUNT(t.id) AS total FROM customers c LEFT JOIN tickets t ON c.id=t.customer GROUP BY c.id,c.name;
-- 5. Which issues have occurred at least twice?
SELECT issue, COUNT(*) AS n, ROUND(AVG(hours),1) AS avg_hours FROM tickets GROUP BY issue HAVING COUNT(*)>=2;
-- 6. Which tickets meet our fictional escalation rule?
SELECT id, CASE WHEN status='open' AND hours>=24 THEN 'escalate' ELSE 'normal' END AS action FROM tickets;
-- 7. Find missing owners and give them a display label.
SELECT id, COALESCE(owner,'Unassigned') AS owner_label FROM tickets WHERE owner IS NULL;
-- 8. Which tickets have lasted longer than average?
SELECT id,hours FROM tickets WHERE hours>(SELECT AVG(hours) FROM tickets);
-- 9. Which customer has the most open tickets? Include ties.
WITH backlog AS (SELECT customer, COUNT(*) AS n FROM tickets WHERE status='open' GROUP BY customer)
SELECT c.name,b.n FROM backlog b JOIN customers c ON c.id=b.customer WHERE b.n=(SELECT MAX(n) FROM backlog);
-- 10. Rank tickets by duration within each customer without collapsing rows.
SELECT customer,id,hours, DENSE_RANK() OVER(PARTITION BY customer ORDER BY hours DESC) AS position FROM tickets ORDER BY customer,position;
