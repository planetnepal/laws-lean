# Is two-thirds "of both Houses" counted in each House, or across both Houses together?

**Our recommendation:** In each House separately: at least two-thirds of the total membership of the
House of Representatives, and at least two-thirds of the total membership of the National Assembly.

**Confidence:** medium.

## The question

Three clauses of the Constitution of Nepal require a vote of "at least two-thirds majority of the total
number of the then members of both Houses of the Federal Parliament":

- **Art. 273(4):** approval of a proclamation or order of a state of emergency;
- **Art. 273(7):** a motion extending the emergency;
- **Art. 274(8):** passing a Bill to amend the Constitution.

Does the requirement mean:

- **(A) each House:** two-thirds of the then members of the House of Representatives *and* two-thirds of
  the then members of the National Assembly, each House voting separately; or
- **(B) both together:** two-thirds of the combined membership of both Houses, counted as one body?

The difference matters. With 275 members in the House of Representatives and 59 in the National
Assembly, reading (A) needs at least 184 and 40 votes; reading (B) needs 223 of 334 in total, so a
measure could pass with, for example, 200 votes in the House of Representatives and only 23 in the
National Assembly.

## Provisions

### Constitution of Nepal, Art. 273 (state of emergency) and Art. 274 (amendment)

- **Document:** नेपालको संविधान, Law Commission consolidation with the first and second amendments
  (Bhadra 2081). English: Law Commission translation.
- **Pages:** English translation p. 160 (Art. 273) and p. 163 (Art. 274(8)).
- **Link:** [Law Commission listing](https://lawcommission.gov.np/category/1807)

**Art. 273(4)**

> उपधारा (३) बमोजिम अनुमोदनका लागि पेश भएको घोषणा वा आदेश संघीय संसदका **दुवै सदनमा तत्काल कायम रहेका
> सम्पूर्ण सदस्य संख्याको कम्तीमा दुई तिहाइ बहुमतले** अनुमोदन गरेमा त्यस्तो घोषणा वा आदेश भएको मितिले तीन
> महीनासम्म कायम रहनेछ ।

> In case the Proclamation or order laid for approval pursuant to clause (3) is approved by **at least a
> two-thirds majority of the total number of the then members of both Houses of the Federal Parliament**,
> the Proclamation or order shall continue in force for a period of three months from the date of its
> issuance.

**Art. 273(7)**

> उपधारा (६) बमोजिमको प्रस्ताव संघीय संसदका **दुवै सदनमा तत्काल कायम रहेका सम्पूर्ण सदस्य संख्याको कम्तीमा
> दुई तिहाइ बहुमतले** पारित भएमा त्यस्तो प्रस्तावमा उल्लिखित अवधि सम्मका लागि संकटकालीन अवस्थाको घोषणा वा
> आदेश कायम रहनेछ ।

> In case a motion referred to in clause (6) is adopted by **at least two-thirds majority of the total
> number of the then members of both Houses of the Federal Parliament**, the Proclamation or order shall
> continue in force for the period referred to in that motion.

**Art. 274(8)**

> प्रदेश सभाको सहमति आवश्यक नपर्ने वा उपधारा (५) बमोजिम बहुसंख्यक प्रदेश सभाबाट स्वीकृत भई आएको विधेयक
> संघीय संसदका **दुबै सदनमा तत्काल कायम रहेका सम्पूर्ण सदस्य संख्याको कम्तीमा दुई तिहाइ बहुमतबाट** पारित गर्नु
> पर्नेछ ।

> A Bill which does not require the consent of the Provincial Assembly or a Bill accepted by a majority
> of the Provincial Assemblies pursuant to clause (5) shall be adopted by **at least two-thirds majority of
> the total number of the then members of both Houses of the Federal Parliament**.

## The disputed words

**दुवै सदनमा … सम्पूर्ण सदस्य संख्याको** — "of the total number of the then members **of both Houses**".
The Nepali puts the Houses in the locative ("**in** both Houses", सदनमा), which reads most naturally as a
vote taken in each House. The English "of both Houses" can be read either way. We follow the Law
Commission English and make no recommendation on the translation; the question is which reading the
provision carries.

## Readings

- **(A) Each House separately (recommended).** The locative दुवै सदनमा places the count within each
  House. Bills under Part 9 pass through each House in turn, and our understanding is that the Second
  Amendment (2077) was passed this way, by separate votes in the House of Representatives and the
  National Assembly; counsel should confirm that practice. On this reading the National Assembly holds
  a separate veto over emergency approvals and amendments.
- **(B) Both Houses together.** "Total number of the then members of both Houses" can be read as one
  combined membership. Nothing in Art. 273 or 274 provides for a joint sitting to take such a vote,
  which weighs against this reading.

## What we need from counsel

1. Which reading applies to Art. 273(4), 273(7) and 274(8)? Is it the same for all three?
2. If (A): when the House of Representatives is dissolved, Art. 273(8) gives its emergency powers to
   the National Assembly. Is the two-thirds then counted in the National Assembly alone?
3. Is there any decision of the Supreme Court, or parliamentary practice, that settles the point?

## How the encoding handles it until you answer

The drafts record what the text states: `threshold(..., federal_parliament, two_thirds, total_members)`.
Whether that is counted per House or combined is left open, not guessed.
