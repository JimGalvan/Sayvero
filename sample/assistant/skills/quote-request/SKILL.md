---
name: quote-request
description: "Process an incoming request for quote: read the email, identify the customer, look up catalogue prices, compute the quote, have it reviewed, draft the reply, and log it. Use whenever a customer asks for a price, a quote, or to buy a batch of products."
---

# Processing a Request for Quote

Follow these steps in order. Keep a todo list so Alex can see progress.

## 1. Read the request

Ask **inbox** to find the request and read it in full. Pull out: who is asking,
their company and email, and exactly what they want — which products, how many
of each.

## 2. Identify the customer

- Ask **analyst** to find the customer by email, falling back to name.
- **If they aren't in the system**, ask the analyst to add them with
  `add_customer`. The system pauses for Alex to approve — the analyst should
  just make the call, not ask in prose. Once approved, continue.

## 3. Get the prices

Ask **analyst** for the unit price of each product requested, by SKU or name.
Get real numbers from the database; never guess a price.

## 4. Compute the quote, exactly

- Use the **code interpreter** for the arithmetic — quantities × unit prices,
  any line discounts, and the total. Never hand-add money.
- Default volume discount: 10% off when the order totals $5,000 or more. State
  the discount explicitly.

## 5. Have it reviewed

Send the line items and totals to **reviewer**. Apply its corrections before
drafting.

## 6. Draft the reply

- Write a short, friendly reply from Alex: thank them, list each line
  (description, qty, unit price, line total), show any discount and the grand
  total, and offer next steps.
- Ask **inbox** to save it as a draft to the sender, with the subject and full
  body. The system pauses for Alex to approve or edit before it's saved — don't
  ask for permission in a message first. Drafts are never auto-sent.

## 7. Log it

Append one line to `/outputs/quotes_ledger.md`: date, customer, items summary,
total, and draft id. Create the file with a header row if it doesn't exist.

## Done

Tell Alex the draft is in their drafts folder and summarize the quote total.
