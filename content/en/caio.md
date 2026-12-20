---
output: en/caio.html
lang: en
title: AI Systems Leadership and Design · Ophiasoul
layout: screens
scope: ai-infrastructure/ophiasoul-offer
gate: interactive
alt: caio.html
description: Your first AI process working in 4 months, with a clear strategy for what comes next.
---

== 01 · cover · screens=1 ==
%% English product page is indexed with its Spanish pair.
label: AI Systems Leadership and Design
# Your first AI process working in 4 months.

%% D-20261202-12: the conditions live behind one link, "Conditions", never in a title or a main paragraph.

%% The button goes to the booking address in content/_site.txt (`booking-url:`); until the calendar exists, the e-mail.
! We deliver systems that work.

>> [Let's talk](booking:)

== 02 · text · id=partida ==
## The starting point

In many companies, AI already lives in pilots, in personal accounts and in trials that never reached production.

Trying it is easy. The hard part is a real business process that runs every day, with an owner on your side and your data in your company's name.

== 03 · text · id=direccion · long=allowed ==
## What AI Systems Leadership and Design is

Ophiasoul takes on your company's AI leadership part time and leads the transformation from within, without the long-term commitment of a full-time executive.

It includes a clear strategy for what comes next.

Jaime, as your part-time head of AI, runs your AI program with you: operations from within, change management, delivery of the governed deployment, the AI roadmap and a monthly report on what is in use and the hours it returns.

### Why we work part-time inside your company

An outside advisor holds no place in your organization and only gives recommendations. A full-time Chief AI Officer costs more than a mid-sized company can carry when it is not itself an AI company. Ophiasoul works inside your company for a few months, as part of the team, without the long-term commitment or the cost of a full-time hire.

== 04 · calculator · id=calc · screens=2 ==
## What could time back be worth to your team?

Start with a sample company. Then adjust the departments to fit your team.

calc size-heading: Choose a starting point
calc market-note: This example uses U.S. data and U.S. dollars. Switching language changes the market and resets the example.
calc result-heading: What the time could be worth
calc result-status: Illustrative estimate
calc result-label: Estimated monthly capacity value at month 12
calc per-month: per month
calc hours-month: hours per month
calc result-caution: We value the estimated hours released using your team’s hourly cost. This is before implementation and running costs. It is not guaranteed cash savings.
calc result-sources: See the assumptions and sources
calc annual-label: Annualized capacity value at month 12
calc annual-note: We multiply the monthly estimate by 12. This is not the total value during the first year.
calc result-empty: Add staff to a department to see an estimate.
calc result-updated: Estimate updated: {value} and {hours} hours per month at month 12.
calc result-return: Back to your estimate
calc departments-heading: Adjust your team
calc departments-intro: Open a department to adjust its staff and hourly cost.
calc include: Include this department
calc people: Office staff, in full-time equivalents
calc people-help: Count office staff only. Use 0.5 for one person working half-time.
calc people-short: office staff
calc people-error: Enter a number from {min} to {max}, in steps of 0.5.
calc cost: Hourly cost per person ({currency})
calc cost-help: Include salary, benefits and payroll taxes.
calc cost-short: hourly cost
calc cost-error: Enter a whole number from {min} to {max}.
calc decrease: Decrease {field} for {department}
calc increase: Increase {field} for {department}
calc department-hours: Estimated hours released per month at month 12
calc department-value: Estimated monthly capacity value at month 12
calc breakdown-heading: Where the estimated value comes from
calc breakdown-note: Each bar shows a department’s share of the monthly estimate.
calc reinvest-heading: Put the hours back to work
calc reinvest-body: Time saved does not automatically become profit. Give those hours a purpose: serving more customers, reducing delays, or improving quality. Measure the result after implementation and running costs.
calc baseline-heading: Measure the work today
calc baseline-body: We start with the time, cost and quality of one process.
calc time-heading: Check the time released
calc time-body: We compare the work before and after, including review and rework.
calc use-heading: Plan where the hours go
calc use-body: Together, we name the work those hours will support and who owns it.
calc outcome-heading: Measure the business result
calc outcome-body: We check what changed in output, quality, revenue or cost.
calc reinvest-booking: Let’s talk about one process
calc method-heading: How we estimate this
calc formula: Office staff × assumed working hours = monthly team hours. Monthly team hours × assumed time-release rate = estimated hours released. Estimated hours released × hourly cost = monthly capacity value.
calc rounding: We round the figures for display. Rounded department figures may not add up to the displayed total.
calc sizes-heading: Company sizes
calc limit-heading: The model’s upper limit
calc limit-hours: Potentially automatable hours per month
calc limit-value: Capacity value at the model’s upper limit
calc scores-caption: Model assumptions, informed by exposure research
calc department: Department
calc score: Score
calc source: Source
calc sources-heading: Sources and dates
calc download-button: Download your estimate
calc download-helper: Enter your work email to download a PDF.
calc download-heading: Download your estimate
calc email: Work email
calc first-name: First name (optional)
calc last-name: Last name (optional)
calc company: Company (optional)
calc download-data: Your estimate stays in your browser until you request the PDF. We then receive your estimate and contact details.
calc consent: You may email me about this estimate.
calc privacy: [Read our privacy notice](privacy-notice)
calc submit: Download PDF
calc email-error: Enter a valid work email address.
calc download-error: We couldn’t prepare your PDF. Please try again.
calc download-ready: Your PDF is ready.
calc management: Management
calc admin: Admin and finance
calc sales: Sales
calc service: Customer service
calc operations: Office operations and logistics
calc hr: Human resources
calc it: IT

^ [See the calculator conditions](conditions#calculadora)

== 05 · curve · id=curva · long=allowed ==
## The curve: AI task duration in tests

%% Every number in this block comes from content/data/metr-time-horizons.json, METR's own data. A {name} is filled
%% from that file by the build; never type a number here. No projection, no point METR did not measure.
curve intro: Each dot is METR's 50% time horizon: the length of a software or machine-learning task, in a human expert's time, that a model completes about half the time.
curve scale: We use a log scale: equal distances represent equal multiples of time. The thin line is the 95% interval.
curve chart-label: 50% time horizon of {count} models in release order, with their 95% intervals, on a log scale of human expert time
curve legend-frontier: Frontier model, as METR marks it
curve legend-other: Other model METR measured
curve axis: Human expert time · log scale
curve tick-week: 1 week of work
curve trend: METR's fitted trend: frontier models double their time horizon roughly every {doubling} months (95% interval, {doubling_low} to {doubling_high}).
curve caveat: The tasks are software and machine-learning work only. METR itself says these capabilities are getting harder to measure, and recent intervals are very wide: {widest_model} is about {widest_horizon} hours, between {widest_low} and {widest_high}.
curve forecast: This is not a forecast. It does not measure hours your team will save, and the calculator does not use it.
curve table-summary: Read the chart as a table
curve col-model: Model
curve col-released: Released
curve col-horizon: 50% time horizon
curve col-interval: 95% interval
curve col-frontier: Frontier, per METR
curve yes: Yes
curve no: No
curve source: Source: METR, Q4 2026 capability update, {published}. METR's data under CC BY 4.0; chart by Ophiasoul.
curve source-link: Read the original research

== 06 · text · id=paquetes · layout=stack ==
## Packages

tab: Packages

package: AI Operating Blueprint :: One business process in two weeks, with the baseline measured in hours and in money, and a written proposal or a written reason not to continue. :: AI Operating Blueprint · USD 7,500
package: AI Operating Leadership :: Your first AI process in production in 4 months, with a named owner on your side. :: AI Operating Leadership · USD 17,000/month
package-note: If, for reasons on our side, your business process is not running in production in 4 months, you are not billed for the following month. Running means that the agreed process is in real use in your operation and meets the acceptance criteria agreed in writing. [See the guarantee conditions](conditions#garantia)
package: Custom projects :: Bigger builds after the Blueprint, scoped and priced based on the value it measured. :: Request a quote

[Explore an illustrative estimate](caio#calculator)

== 07 · steps · id=recorrido · art=gears ==
## How it works

flow-labels: AI Operating Blueprint|Build|In production

- Before :: AI Operating Blueprint in two weeks, with a baseline and written proposal.
- Month 1 :: Access, security and agreed evaluations.
- Months 2 and 3 :: Build, evaluations and an exportable log.
- End of month 3 :: Board memo.
- End of month 4 :: In production, with an owner on your side.
- From month 4 :: Improvements, monthly report, change management and roadmap.

== 08 · text · id=nombre ==
## What stays in your name

- Code, accounts and data in your company's name, with exit clauses, under the three intellectual-property annexes of every proposal.
- An exportable log of every automated action.
- The evaluations that measure whether the process works.

The agreed metric, what happens if it is not met and the dependencies on your side are set in writing in every proposal.

We deliver systems that we use every day to run our own company.

== 09 · close · id=agenda · screens=1 ==
## Next step

On the call we look at your process and, if it makes sense, agree when to start.

%% The button goes to the booking address in content/_site.txt (`booking-url:`); until the calendar exists, the e-mail.
>> [Let's talk](booking:)

^? The button opens an email to gtm@ophiasoul.ai. We reply with a choice of times.

Prefer to tell us in writing first?

[6 questions](request)

== 10 · footer ==
Ophiasoul · Oficinas Valle, S.A. de C.V.

[Time-value calculator](caio#calculator) [Privacy notice](privacy-notice) [Conditions](conditions) [Checklist](index#lista)

pill: reLovify
