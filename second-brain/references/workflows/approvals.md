# approvals (every morning): find sign-offs, draft replies, never send

1. Search mail from the last 3 business days (or since the last `approvals` log entry). If mail is down, read the `raw/` email captures for that window, or ask the user to paste, for requests needing the user's sign-off:
   "approve", "approval", "sign off", "sign-off", "your OK", "PO", "purchase requisition", "invoice", "expense", "SOW", "change request",
   "access request", "budget", plus workflow-system notifications (Ariba, Coupa, Concur, ServiceNow, Veeva, DocuSign). Skip threads where the user already replied.
2. For each one, extract: requester, what's being approved, the amount or scope, the deadline, and what's needed. Check the wiki (`brain context`) for
   relevant history, such as the budget owner, prior decisions or a pattern of pushback.
3. Classify each as **Routine** (within norms, so draft an approval), **Needs a look** (unusual amount, missing info or a policy question, so draft a clarifying
   question), or **Not mine** (draft a redirect).
4. **Drafts**: if the mail-draft tool is live, create a reply draft in the thread. Otherwise write it to `outputs/approvals/YYYY-MM-DD.md`, below the table from step 5.
   Drafts are short, in the user's voice, and never claim an approval happened in a system (e.g. "Approved from my side — please proceed in Ariba").
   Approvals that must happen *inside* a system (Ariba, Concur, DocuSign, Veeva) get a link and a reminder, not a draft that pretends to approve.
5. Put a summary table at the top of `outputs/approvals/YYYY-MM-DD.md` (requester | item | amount | deadline | class | draft location).
6. `brain log approvals "<n> found: <n> routine, <n> need a look, <n> not mine"`. Reply with the table. Never send anything.
