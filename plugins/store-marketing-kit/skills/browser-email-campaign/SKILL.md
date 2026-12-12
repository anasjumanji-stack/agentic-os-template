---
name: browser-email-campaign
description: Have Claude drive an email tool in the browser (Mailchimp, Shopify Email or similar) to add a contact list, build the email from a design, write the copy and stop at Send for the owner's approval; also works from the phone. Use when the user wants to email subscribers or customers, a newsletter, a reminder to registrants, a new-product announcement, "ابعت إيميل للمسجلين", or Mailchimp work done for them.
---

# Browser email campaign

Claude opens the email tool in a browser where the owner is already signed in, uploads the
list, builds the email and leaves it ready; the owner reviews and approves the send.

Method source: lessons 5, 6 and 7 of the public Instagram series "Claude in Marketing" by
Nada Odeh (@nad.aodeh): Claude in Chrome opened Mailchimp, added the audience, placed the
design and sent the email; later the same from the phone. Rewritten here for an online store;
not affiliated with her.

## What it needs

- A browser Claude can drive: Claude in Chrome (the owner's Chrome) or the built-in browser
  of the Claude desktop app, already signed in to the email tool. Claude never types the
  password; the owner signs in.
- The email tool: Mailchimp (a Mailchimp connector also exists in Claude's directory),
  Shopify Email for store customers, or another the owner uses.
- From the phone: a Claude conversation linked to the computer where the browser and the
  files live (the computer must be on).

## Steps

1. **Brief**: who receives it, why they agreed to hear from you, subject idea, one goal
   (click to product, come to the event), the design or template to use, send time.
2. **Consent check**: only people who opted in to marketing. Store customers who did not
   tick marketing consent are excluded. Every email keeps the unsubscribe link.
3. **List**: clean it (dedupe, valid format), upload or tag it in the audience.
4. **Build**: new campaign → template or the given design → subject (under 50 characters),
   preview text, body (one idea, one button), the product link with UTM tags
   (`utm_source=email&utm_medium=newsletter&utm_campaign=<name>`).
5. **Test**: send a test to the owner's own address; check links, images, mobile view.
6. **Stop at Send.** Show the owner: audience name and count, subject, first lines,
   scheduled time. Only his yes for this campaign presses Send or Schedule.
7. **After 48 hours**: open rate, click rate, orders from the UTM; one lesson for next time.

## Store ideas

New product to customers who opted in; back-in-stock note; abandoned-checkout reminder
(use the store's built-in automation where it exists); a "how to install it" email after delivery.

## Rules

Never send to a bought or scraped list. Never invent a discount or deadline. Never paste
the account password or an API key into chat. One approval = one campaign.
