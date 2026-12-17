# Business-rule cases

Use only the rows that the traced code can reach. Skip domains this change does not touch.

## Pricing and tax

- Missing price list for the branch, then the tenant default. Record which one wins today.
- Effective-dated price: document date versus today.
- Discount percent over 100, negative discount, and a discount greater than the line net.
- Header discount allocated across lines. Look for a remainder line that absorbs rounding.
- Tax on the discounted base versus tax on the gross with discount after tax.
- Mixed tax rates on one document. A single header rate is a bug if lines carry rates.
- Zero-rated and exempt are different. Do not collapse them unless the code already does.
- Inclusive tax extracted from a gross amount leaves a rounding remainder. Find where it is posted.
- Foreign currency: rate source, rate date, and whether the ledger stores transaction currency, base currency, or both.
- `float` or `money` in SQL versus `decimal` in C#. `money` rounds to four places.

## Documents and workflow

- Draft, submitted, approved, posted, void, cancelled. List the transitions the code allows.
- Editing a line after approval. If the code forbids it, do not bypass the status check.
- Partial payment, overpayment, and a credit note applied to more than one invoice.
- Two users posting the same draft. Look for a status condition in the `UPDATE` or a unique token.
- Reversal: quantities and amounts flip, and the original id is stored. A delete of a posted row is a finding.
- Number sequences. A gap may be legal. A duplicate is not. Check the sequence under transaction.

## Stock and quantities

- Unit of measure conversion before or after price. Conversion rounding can change the extended price.
- Negative stock allowed or rejected, and whether the check is in the procedure or only in the UI.
- Goods received but not invoiced, or invoiced but not received. Do not close one document from the other unless that link exists.

## Tenancy of the rule

- A price list, tax code, or discount owned by another tenant must not resolve by id alone.
- Branch override versus tenant default. A null `BranchId` means what the existing query treats it as.
- A sync replay must not post the same document twice. Look for an idempotency key or a client document id.
