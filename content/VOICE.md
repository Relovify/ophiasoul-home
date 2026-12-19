# How the Ophiasoul site sounds

Every page of ophiasoul.ai is written in one voice: the warm, plain first person of the home page and the
Quién está detrás page. Read this before you write or change a page, and check the page against it before it
ships. The build checks the mechanical points (the last section); the rest needs a person or a polish pass.

Status: draft for review, 19 December 2026.

## Who is speaking

- **Ophiasoul speaks as "we"** («nosotros»): «Entregamos sistemas que funcionan.»
- **Jaime speaks as "I" only in a letter** signed by him, such as a questionnaire: «Soy Jaime y dirijo Ophiasoul.»
- **The Quién está detrás page talks about Jaime** in the third person.

## Who we are talking to

- **Spanish: tú, never usted.** «Agenda tu llamada», «tu empresa», «puedes dejar en blanco lo que no aplique».
  The plural «ustedes» is fine: it is the everyday plural in Mexico.
- **English: you**, plain and direct.
- The reader is the person who runs a mid-sized business. Write to them, not about "clients" or "users".

## How a sentence sounds

- **Short.** One idea a sentence. If a sentence needs a comma and an "and" and a "which", split it.
- **Plain words for what a system does.** Say what happens in the reader's week, not how the system is built.
- **Warm, never pushy.** Ask, don't demand: «¿qué te acomoda más?», not «Indica tu preferencia».
- **Show you read their side.** «Vi los agentes que construyeron», not «En tu sitio muestras agentes».
- **The returned time is the subject, not the technology.** The system is how; the time is why.
- **Calm competence.** No hype, no fear of missing out, no countdowns.
- **Numbers only with a source and a date.** No promised hours saved.
- **The spine sentence never changes:** «Entregamos sistemas que funcionan.» / "We deliver systems that work."

## Before and after

These come from the ClickFocus questionnaire rewrite of 18 December 2026.

| Before | After |
|---|---|
| Hola, Manuel. Dirijo Ophiasoul. Vendemos Dirección de IA y diseño de sistemas a empresas medianas. | Hola, Manuel: *(its own line)* Soy Jaime y dirijo Ophiasoul. Acompañamos a empresas medianas con Dirección de IA y diseño de sistemas. |
| Leí clickfocus.mx. Varias preguntas retoman lo que publicas. | Leí clickfocus.mx con calma, y varias preguntas parten de lo que ahí cuentas. |
| Bajo nuestro contrato, ¿prefieres precio fijo por entregable, tarifa por hora o por día? Indica tu tarifa por nivel. | Trabajando bajo nuestro contrato, ¿qué te acomoda más: precio fijo por entregable, tarifa por hora o por día? Cuéntanos tu tarifa por nivel. |
| ¿Cuánto tiempo necesitas para sumar ingenieros? ¿Con cuánto aviso podemos reducir el equipo? | Cuando haga falta más gente, ¿cuánto tiempo necesitas para sumar ingenieros? Y si hay que reducir el equipo, ¿con cuánta anticipación necesitas que te avisemos? |
| Tu equipo · Disponibilidad | Tarifa y disponibilidad · Cuándo podrías empezar |

What changed: a person introduces himself, the questions sound like a conversation, and the headings say what
the reader will answer instead of naming a category.

## How a page is laid out

- **A letter opens with the greeting on its own line:** «Hola, Manuel:» in Spanish (a colon), "Hi Joe," in
  English (a comma). The letter starts on the next line.
- **Headings go in order.** A page has one h1. An h3 sits under an h2, never straight under the h1.
- **One idea a block, no walls of text.** The build already limits the words in a paragraph, a block and a list.
- **Lines hold to the reading measure** (about 63 characters) and the reading line height. Text under a centred
  title sits in a column centred under it.
- **Sizes and gaps come from the shared tokens** at the top of `src/site.css`: the type sizes, `--space-label`,
  `--space-head`, `--space-para` and `--space-block`. A page never sets its own heading size or gap; the five
  hand-written pages take theirs from the `standalone-type` block of the same file.

## Before a page ships

1. Run `python3 build.py --check`. It refuses the words below, a greeting run into the letter, headings out of
   order, and a standalone page that sets its own heading sizes or gaps.
2. Send the page's text through a polish pass with this guide attached, then read the result yourself.
3. Look at the page on a phone and on a desktop.

## Words the build refuses

The build reads this list. Each line is one word or phrase, matched as a whole word in the visible text of every
page, in any case. A line may end with `except on` and the pages where the word is allowed.

- `usted` — Spanish is written in tú.
- `HighLevel` — the platform is called LeadConnector.
- `GoHighLevel` — the platform is called LeadConnector.
- `consultoría` — Ophiasoul is not a consultancy; the Cómo trabajamos page uses it once, to contrast. except on explicacion-consultoria.html
- `consulting` — Ophiasoul is not a consultancy.
- `consultancy` — Ophiasoul is not a consultancy. except on en/how-we-work.html
- `game-changer` — hype.
- `revolucionario` — hype.
- `revolutionary` — hype.
- `disruptivo` — hype.
- `disruptive` — hype.
- `unleash` — hype.
- `unlock` — hype.
- `leverage` — jargon; say "use".
- `delve` — jargon.
- `synergy` — jargon.
- `sinergia` — jargon.
- `10x` — a promise with no source.
- `cutting-edge` — hype.
- `de vanguardia` — hype.
- `done-for-you` — not how Ophiasoul works.
- `agent fleet` — internal name.
