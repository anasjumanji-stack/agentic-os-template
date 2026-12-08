# Stage: competitors

Every buyer already solves this problem somehow. Find out how, what they pay
and what they hate about it, so the business starts from a gap, not a guess.

## Rules

- **Public sources only, every fact linked.** Websites, price pages, menus,
  marketplace and map listings, app stores, review sites, Reddit, news, and
  the social pages where the market actually sells (in many markets that is
  Instagram, Facebook pages and groups, TikTok and WhatsApp catalogues, not
  websites). If a source cannot be reached, say so.
- **Read, do not scrape.** Read pages as a person would; respect site terms.
- **Quotes are verbatim**, short, linked. Research, never testimonials.

## Step 1: who is there

From `founder/idea.md`:

| type | meaning | matcha café | online home-goods store |
|---|---|---|---|
| Direct | same thing, same buyer | other matcha bars nearby | other online stores and pages selling the same items |
| Indirect | different product, same job | coffee shops on the street | local home-goods shops, supermarket aisles |
| Substitute | solved without a business | matcha powder at home | global marketplaces, doing without |

Aim for 5 to 10 direct and indirect, plus the main substitutes. Local: search
the map for the exact area. Online: search how a buyer would ("best <thing>
for <who>", "<thing> alternative", the local-language name).

## Step 2: the facts

One row per competitor in `founder/competitors.csv`:

`name,type,url,location_or_channel,price_of_comparable_item,currency,delivery_and_payment,what_it_sells,positioning_line,rating,review_count,source_date`

`positioning_line` is their own headline, copied. The price is for the item
closest to what the new business sells, with what it includes (delivery,
warranty, installation).

## Step 3: what their customers say

For the top 3 to 5, read reviews and public comments (1 to 3 stars first,
then "love it, but..."). Group recurring complaints into themes with counts
and one or two linked quotes each. A theme with under three mentions is thin;
mark it.

## Step 4: the map and the gap

Write `founder/competitors.md`:

1. The table, sorted by how directly each competes.
2. Price range for the comparable item: lowest, median, highest.
3. A positioning map in text: two axes that matter to this buyer (price and
   convenience, quality and speed...) and where each competitor sits.
4. The complaints, ranked, with links.
5. **The gap**: what nobody does well that this business could, tied to the
   evidence. No gap? Say so plainly; that is the most useful result here.
6. The threat: who could copy the business fastest, and how.

## Output

`founder/competitors.csv`, `founder/competitors.md`. Next: consumer (uses
the complaints as real objections) and pricing (uses the price range).
