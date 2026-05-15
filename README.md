
# FBS Backend Interview Repo

Tasks:
1. Explain request flow: Router -> Service -> DB -> Response
2. Find bugs:
   - Duplicate claims allowed
   - No pagination
   - Approved claims can be edited
3. Implement:
   - Pagination
   - Duplicate prevention within 24h
   - Claim workflow: Pending->Under Review->Approved/Rejected
4. Explain JWT flow
5. Optimize query:
SELECT * FROM claims WHERE patient_name='John';
(100M rows)

Bonus:
- Add audit logs
- Add DB constraints
