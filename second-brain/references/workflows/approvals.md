# approvals: find sign-offs, draft replies, never send

1. **Window**: since the last `approvals` log entry, or 3 business days. If mail is down, use `raw/` email captures from that window or ask the user to paste.
2. Search for approval requests: approve, approval, sign off, your OK, PO, requisition, invoice, expense, SOW, change request, access request, budget,
   plus notifications from Ariba, Coupa, Concur, ServiceNow, Veeva, DocuSign, Workday, and Jira Service Management approvals pending on the user
   (JQL: `approver = currentUser() AND "Approvals" = pending()` where supported). Skip threads the user already answered.
3. For each one: requester, item, amount or scope, deadline. Run `brain context` on the requester or project only if the request is unusual.
4. Classify it as Routine (draft an approval), Needs a look (draft one clarifying question) or Not mine (draft a redirect).
5. Drafts are ≤4 lines in the user's voice, created as mail drafts in the thread, or written to `outputs/approvals/<date>.md` below the table.
   Approvals that must happen inside a system (Ariba, Concur, Veeva, DocuSign, Workday) get a link and a reminder, never an email claiming approval.
6. Put this table at the top of `outputs/approvals/<date>.md`: requester | item | amount | deadline | class | draft.
7. `brain log approvals "<n>: <n> routine, <n> look, <n> not mine"`. Return the table.
