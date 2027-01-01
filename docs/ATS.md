# 🤖 ATS guide

How an applicant tracking system (ATS) reads, stores and sorts a CV, what this template does about it, and
what is left to do for each application. The facts come from the [sources](#-sources) at the end, read
between 29 December 2026 and 1 January 2027; where they are weak or disagree, the text says so.

**Contents:** [In short](#-in-short) · [What happens to a CV](#-what-happens-to-a-cv) ·
[How the tools search](#-how-the-tools-search) ·
[Rules for the file](#-rules-for-the-file) · [Rules for the words](#-rules-for-the-words) ·
[What a person looks at](#-what-a-person-looks-at) ·
[For each application](#-for-each-application) · [What does not help](#-what-does-not-help) ·
[Known limits](#-known-limits) · [Your rights](#-your-rights) · [Sources](#-sources)

## 🎯 In short

1. **The file must be read without a mistake.** This is done once, in the template, and `make ats` checks it.
2. **The words must be those of the offer.** Recruiters search and filter by keyword, and some tools match a
   keyword exactly. This is done for each offer, and `make match` helps.
3. **The answers of the form count as much as the CV.** The automatic rejections described by the vendors
   work on these answers, not on the text of the CV.
4. **A person decides in most cases.** The CV must also convince in a quick read: see
   [what a person looks at](#-what-a-person-looks-at).

## 🔄 What happens to a CV

| Step | What the software does | What can go wrong |
| --- | --- | --- |
| 1. Conversion | turns the PDF or Word file into plain text | columns are mixed, a scanned page has no text, words are glued or cut |
| 2. Parsing | finds the sections, then the jobs, employers, dates, degrees and skills | an unusual heading, a job without dates, contact details in a page header |
| 3. Storage | fills the profile of the candidate; the file stays attached | fields left empty or wrong: they are corrected by hand |
| 4. Rules | applies the rules of the employer to the answers of the form | a wrong answer on the work permit, the place or a licence |
| 5. Search | the recruiter filters by keyword, stage, place or tag; some tools add a match score | the CV says the same thing with other words |
| 6. Reading | a person opens the CV, often in the order of arrival | the list is long, and the reading stops once enough candidates are found |

### Does an ATS reject a CV by itself?

Rarely because of its text, as far as the sources can tell:

- In the interviews of [Enhancv][enhancv], 23 of 25 recruiters said that their ATS rejects nobody for the
  format or the content of a CV. The other two had a threshold on a match score. The sample is small and
  American, and Enhancv sells a CV builder.
- The rejection rules of [Greenhouse][gh-rules] and [Ashby][ashby] use the answers to the questions of the
  form. Most recruiters interviewed by Enhancv use such questions: work permit, licence, place, degree.
- [France Travail][ft] describes the same thing in France: the software sorts and filters, a person decides.
  [Flatchr][flatchr], a French ATS, says that it puts the best matches on top and rejects nobody without a person.
- No published study was found behind the figure of "75 % of CVs rejected by robots".

A CV that is badly read or worded is not rejected: it is not found. The result is the same.

## 🔎 How the tools search

The same CV does not come up the same way in every tool:

| Tool | A search for keywords | Order of the results |
| --- | --- | --- |
| [Oracle Taleo][taleo] | exact words, all of them required; an option adds related words | not described |
| [SAP SuccessFactors][sap] | one of the words is enough; also finds words of the same family | words matched first, then how often each appears; shown as stars |
| [Cornerstone][csod] | one of the words is enough; quotation marks for an exact phrase | not described; a separate [match score][csod-match] is optional |
| [Teamtailor][teamtailor] | the text of the CV, the tags, the letter; `AND`, `OR`, `NOT` | not described |
| [Greenhouse Talent Rediscovery][gh-search] | exact match of the keyword | not described |

- **Which tool it is.** The address of the form often says so: `taleo.net`, `successfactors.eu`, `greenhouse.io`,
  `ashbyhq.com`, `myworkdayjobs.com`, `smartrecruiters.com`, `icims.com`, `teamtailor.com`.
- **What a match score uses.** The one of Cornerstone compares the skills, the titles of the past jobs and the
  level of seniority with the offer. The documentation describes a way to sort, not a rejection.
- **The last CV sent is the one that counts.** Cornerstone searches the most recent CV, Taleo the three most
  recent files. Do not send a weaker version later to the same company.

## 📄 Rules for the file

| Rule | Why | In this template | Checked by |
| --- | --- | --- | --- |
| One column, no table, no text box | [Greenhouse][gh-parse] and [France Travail][ft] name columns and tables among the causes of bad parsing, [Textkernel][tk-columns] columns | single column, no table | `make ats`: same words, sections in order |
| Text, not an image | a scanned page has no text; [Workday][workday] asks for no image at all | no picture, icon or skill bar | `make ats`: fonts and words |
| Contact details in the body, at the top | Greenhouse names contact details in a page header, a footer or a text box as a cause of bad parsing; [Oracle Recruiting][oracle] does not parse a CV with a footer | first lines of the page | `make ats`: name first, email found |
| Usual section headings | the parser recognises them to split the CV | `PROFESSIONAL EXPERIENCE`, `SKILLS`, `EDUCATION`... | `make ats`: order of the headings |
| A title, an employer and dates for each job | a job without dates gives no length of experience | `\cvevent`, then `\cvplace` | reading |
| Each date on the line of what it dates | a parser works with lines: [RChilli][rchilli] finds no employer when the period of the job is cut over two of them | `\gapfill`: real spaces fill the gap before a date on the right | `make ats`: warning when a date stands alone |
| Dates with a four-digit year | `09/2023` is clear, `09/23` is not; France Travail prefers the month in letters | `09/2023 - 08/2026` | reading |
| Words never cut or glued | a keyword cut in two is not found | no ligature, no hyphenation, `\B{...}` and `\I{...}` | `make ats`: every word is in the `.tex` |
| A light file | Greenhouse does not parse a file over 2.5 MB | about 0.2 MB | reading |

### PDF or Word?

The sources do not agree. Greenhouse reads both. France Travail puts `.docx` first and a PDF with real text
second. [Textkernel][tk-start], whose parser is built into other products, advises against PDF, because the
conversion to text is where most errors come from; [DaXtra][daxtra] also prefers a simple Word file. No controlled
test of PDF against Word was found.

This repository keeps the PDF: the layout is the same everywhere, and six independent programs read the same
words in it. So:

- send the **PDF** by default;
- after the upload, read the fields the form has filled, and correct them;
- if the form accepts only Word, paste the text of the PDF in a plain document, without columns or tables.

## 🔤 Rules for the words

- **The title of the offer.** `\cvtitle` takes the title of the job, when it is honest, without "(F/M)" or the
  reference. The real title of a past job never changes.
- **The words of the offer, as it writes them.** In [Greenhouse][gh-search], a search over past candidates
  finds a keyword only when it matches exactly, and Taleo works the same way by default.
- **The language of the offer.** A French offer says "qualité des données": a CV that only says "Data Quality"
  can be missed. `make match` lists these cases. In 20 offers for data and AI jobs around Paris, read on 30 December
  2026, 10 name generative AI, and 7 of them only write "GenAI" or "IA générative".
- **Acronym and full form, once.** "Natural Language Processing (NLP)" answers both searches. The page is full:
  keep this for the two or three terms that matter most in the offer.
- **Skills inside the jobs, not only in a list.** Textkernel records where it found each skill, when it was last
  used and for how many months; its quality report advises against a skills list that stands alone. The line of
  tools under each mission (`\stack`) is there for that. SuccessFactors ranks higher a CV that repeats the word, and
  DaXtra says the same of its parser: the main skills of the offer belong in the list and in a mission.
- **Full titles and names.** "Senior", not "Sr."; the full name of the employer.
- **One or two figures for each job**: volume, users, time saved. It is for the person who reads, not for the
  software.
- **Only what is true.** Every keyword must stand a question in an interview.

## 👀 What a person looks at

The software finds the CV, a person chooses it. No study describes the perfect CV, and some contradict each
other; these points have something behind them:

| What counts | What the studies say | In this template |
| --- | --- | --- |
| The diploma, the years of experience, the sector, the technologies | the criteria of the first quick reading, for the 40 French recruiters interviewed by [Apec][apec-skills] | the title, the job and its dates at the top, then the skills and the education |
| The experience | the more time 221 recruiters spent on it, and on the education, the more often they kept the CV: [eye tracking][eye] on CVs of computer science students | the first section, with the results inside the missions |
| No spelling mistakes | the chance of an interview falls by 18.5 points with many mistakes, and by 7.3 points with a few: [test with 445 recruiters][spelling] | a reading before each sending, [step 5](#-for-each-application) |
| Clear sentences | help with the writing gave 8 % more hires: [field experiment][writing] with nearly half a million job seekers | one mission, one idea: what was done, on what, and the figures |
| A CV that fits the offer | among the French companies that had trouble hiring managers and engineers, 75 % name the gap between the applications and the profile sought, the first cause: [Apec, 2026][apec-2026] | the words of the offer, and a sentence under the header written for it |

What the sources do not settle:

- **One refusal says little.** In a [test by interviewing.io][coin], two recruiters who read the same CV agreed
  in 64 % of the cases.
- **One page or two.** The sources disagree. One page is a choice here, for a first job after an apprenticeship.
- **Bold text and figures.** No controlled study was found on their effect. They are here to help a quick reading.
- **Software that chooses.** In the same survey of Apec, 8 % of the companies use AI tools for these hires, mostly to
  write the offers.

## 📋 For each application

1. Copy the text of the offer, then compare it with the CV:

   ```sh
   pbpaste | make match OFFER=-
   ```

2. Read the report:

   | Group | What to do |
   | --- | --- |
   | `In the CV` | nothing |
   | `Of these, written another way than in the offer` | use the words of the offer for the main ones, or write both forms |
   | `In the Reserve only` | remove the `%` of the lines that fit, and take out something less useful |
   | `Not in the CV` | add it only if it is true; otherwise leave it out |

   The share of skills at the end is a guide, not a score to push to 100 %: it belongs to this script, not to an ATS.

3. Set `\cvtitle`, `pdftitle` and `pdfsubject` to the title of the offer.
4. Build and check, in this order (for a copy of the CV, add `CVS=<path of the copy>.tex` to each command):
   - `make try`: a test build, with the number of pages and the lines that change;
   - `make`: writes the PDF next to the source, the one `make ats` reads;
   - `make ats`: one page, and its text read by the six programs.
5. Read the whole page once more, only for the language: spelling, agreement, accents, the space before a colon in
   French. A spell checker on the text of the PDF helps; it also reports the names of technologies.
6. Name the file for a person: `CV_Dmytro_Palahin_Data_Engineer.pdf`.
7. Fill in the form with care:
   - the questions on the work permit, the place, the start date and the years of experience can reject by
     themselves;
   - check what was filled from the CV. According to its documentation, [Workday][workday]
     does not fill the languages and the skills: type them;
   - keep the same dates and titles as on the CV and on LinkedIn.
8. Apply early: about half of the recruiters interviewed by Enhancv read in the order of arrival.

## 🚫 What does not help

- **Hidden text** (white, tiny, outside the page): the conversion to text shows it to the recruiter like any
  other words, and DaXtra warns that a parser can detect it and drop the CV.
- **Lists of keywords without context**: they add nothing for a parser that looks at the jobs, and they put off
  the person who reads.
- **Keywords in the metadata of the PDF** as a trick: no source read here says that an ATS ranks them. They are
  set for order, with words that are already on the page.
- **A perfect score on an online tester.** Each one has its own formula, none is the ATS of the company. The CV
  also holds a phone number and an email address: `make ats` and `make match` do the same work without sending
  anything.

## 🧪 Known limits

- **It is not a real ATS.** `make ats` checks the first step, the conversion to text, with six programs. The
  vendors do not say which program they use, and the next steps depend on each product.
- **Dates on the right.** `\gapfill` keeps each date on the line of its entry with five of the six programs.
  Poppler, in its default mode, cuts a line at every wide gap and still puts the dates on lines of their own;
  its `-layout` and `-raw` modes do not.
- **Contact details on one line.** RChilli advises one item per line. The page has no room for it; the email address
  is found by all six programs.
- **`make match` knows only the skills of [`skills.txt`](../scripts/skills.txt)**, and it says nothing about the
  years of experience, the degree or the place.

## 👤 Your rights

- In the EU, a decision with a serious effect on a person, such as losing the chance of a job, may not be made
  by software alone, apart from a few exceptions. The [CNIL][cnil] recalls that the review by a person must be
  real, not a signature.
- A candidate can ask the company whether such a sorting was used, ask for a person to look again, and ask to
  see or delete the data.
- The [AI Act][aiact] puts software that filters applications in its high-risk group. After the change of 2026,
  these rules apply from 2 December 2027, according to the site cited, which is not the Official Journal.

This is a summary, not legal advice.

## 📚 Sources

| Source | What it is | Its weakness |
| --- | --- | --- |
| [Greenhouse: unsuccessful resume parse][gh-parse], [application rules][gh-rules], [Talent Rediscovery][gh-search] | documentation of an ATS, 2026 | says what the product can do, not how often it is used |
| [Ashby: auto-reject rules][ashby] | documentation of an ATS, 2025 | same |
| [Oracle Taleo: keywords][taleo], [Oracle Recruiting: candidate search][oracle] | documentation of two ATS | the Taleo page is of release 21D (2021) |
| [SAP SuccessFactors: candidate search][sap] | support note of an ATS | no date |
| [Cornerstone: quick search][csod], [skills match][csod-match] | documentation of an ATS, December 2026 | the score is an option |
| [Teamtailor: find candidates][teamtailor] | help pages of an ATS, 2026 | says nothing about words of the same family |
| [Flatchr: FAQ][flatchr] | page of a French ATS, 2026 | commercial page |
| [Workday: resume parsing][workday] | documentation of an ATS, 2023 | short, and three years old |
| [Textkernel: getting started][tk-start], [parser output][tk-output], [CVs with columns][tk-columns] | documentation of a CV parser sold to ATS vendors | one parser among several |
| [RChilli: tips for a CV][rchilli], [DaXtra: resume secrets][daxtra] | advice of two CV parsers | RChilli has no date, DaXtra is from 2019 |
| [Enhancv: 25 recruiters on ATS rejections][enhancv] | interviews, September and October 2025 | small American sample, by a seller of CV tools |
| [France Travail: adapter son CV aux ATS][ft] | advice of the French public employment service | several figures without a source |
| [Apec: pratiques de recrutement de cadres][apec-2026] | telephone survey of 1 150 French companies, January and February 2026 | companies of 10 employees or more; the copy read is on the site of a trade union |
| [Apec: l'identification des compétences][apec-skills] | interviews with 40 French recruiters, 2020 | small sample: it shows how they work, not how often |
| [Eye tracking of recruiters][eye] | study with 221 recruiters, 2023 | one American region, CVs of students; a link, not a cause |
| [Spelling errors in CVs][spelling] | experiment with 445 recruiters, 2023 | fictitious CVs; only the summary was read |
| [Help with the writing of a CV][writing] | field experiment, 2023 | an online market for freelance work |
| [interviewing.io: recruiters and CVs][coin] | test with 76 recruiters | American, by a company that sells interview training |
| [CNIL: décisions automatisées][cnil] | the French data protection authority, December 2026 | general, not only about hiring |
| [AI Act, Annex III][aiact] | text of the regulation, on an independent site | not the official publication |

The pages of Lever and Workable could not be read: nothing here relies on them.

[aiact]: https://artificialintelligenceact.eu/annex/3/
[apec-2026]: https://www.force-ouvriere.fr/IMG/pdf/pratiques-recrutement2026.pdf
[apec-skills]: https://corporate.apec.fr/files/live/sites/corporate/files/Nos%20%C3%A9tudes/pdf/lidentification-des-competences
[ashby]: https://docs.ashbyhq.com/global-application-questions-and-global-auto-reject-rules
[cnil]: https://cnil.fr/fr/node/169272
[coin]: https://interviewing.io/blog/are-recruiters-better-than-a-coin-flip-at-judging-resumes
[csod]: https://help.csod.com/help/csod_0/Content/Manager/Recruiting/Candidate_Search_Query/Quick_Search_Tab.htm
[csod-match]: https://help.csod.com/help/csod_0/Content/Manager/Recruiting/Manage_Candidates/Candidate_Skills_Match/Candidate_Skills_Match.htm
[daxtra]: https://info.daxtra.com/blog/resume-secrets
[enhancv]: https://enhancv.com/blog/does-ats-reject-resumes/
[eye]: https://www.mdpi.com/2504-4990/5/3/38
[flatchr]: https://www.flatchr.io/en/faq
[ft]: https://www.francetravail.fr/candidat/vos-recherches/preparer-votre-candidature/cv-lettre-de-motivation-e-mail/logiciels-de-recrutement-ats-ada.html
[gh-parse]: https://support.greenhouse.io/hc/en-us/articles/200989175-Unsuccessful-resume-parse
[gh-rules]: https://support.greenhouse.io/hc/en-us/articles/203105595-Application-Rules-Overview
[gh-search]: https://support.greenhouse.io/hc/en-us/articles/30184390692379-Talent-Rediscovery
[oracle]: https://docs.oracle.com/en/cloud/saas/talent-management/faush/candidate-search.html
[rchilli]: https://www.rchilli.com/tips-for-creating-electronics-resumes
[sap]: https://userapps.support.sap.com/sap/support/knowledge/E/2082085
[spelling]: https://doi.org/10.1371/journal.pone.0283280
[taleo]: https://docs.oracle.com/en/cloud/saas/taleo-enterprise/21d/otrcg/c-advancedsearchkeywords.html
[teamtailor]: https://support.teamtailor.com/en/articles/6121249-find-and-manage-your-candidates
[tk-columns]: https://textkernel.com/learn-support/blog/improving-extraction-from-column-resumes
[tk-output]: https://developer.textkernel.com/tx-platform/v9/resume-parser/overview/parser-output/
[tk-start]: https://developer.textkernel.com/tx-platform/v9/resume-parser/overview/getting-started/
[workday]: https://doc.workday.com/admin-guide/en-us/human-capital-management/recruiting/candidates/set-up-prospects-and-candidates/hdc1552497830785.html
[writing]: https://arxiv.org/abs/2301.08083
