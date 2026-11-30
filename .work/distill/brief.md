# Task: distill viewers' questions to their essence

Below the line of dashes are rows `line number<TAB>question text`. Each is a question a viewer sent to a Vaishnava lecturer's Q&A broadcast (Враджендра Кумар прабху), as listed on a public index page where people search questions by keyword. These rows are too long. Some are raw viewer text where the question is buried in greeting, biography and repetition; others were already edited once and are tidy but still carry more than the question needs. Rewrite each one to its essence, in Russian.

The essence is the question as a person would ask it in one breath, or type into search. Lead with the question. Fold the premise into one subordinate clause, a parenthesis, or a clause after a colon. Tidying the wording while keeping everything is not distilling.

Keep:
- the question itself (every distinct question in the row, each as a short clause);
- the one premise without which the question cannot be understood;
- every searchable keyword: personal and holy names, Sanskrit terms, book and verse references, numbers, episode numbers, and the distinctive topic words a person would type into search;
- markdown links exactly as written, `[label](url)`, when you keep the thing they point to;
- the asker's own words and grammatical person (a first-person question stays first-person), and the form of the row: a request to comment stays a request, a doubt stays a doubt.

Cut:
- greetings, thanks, praise, apologies, «скажите, пожалуйста», «подскажите», «хотел бы спросить», «ответьте, если возможно»;
- self-introduction and life story, unless the question depends on it (then one clause);
- repetition, a second wording of the same question, hedges, filler words;
- every detail that does not change what is being asked: examples after the most telling one or two, sizes, dates and circumstances, what other people said about it, the asker's feelings and side remarks, a second question that only rephrases or slightly extends the first.

Never:
- add a fact, name, term, conclusion or interpretation that the row does not contain (a name merely implied stays implied); only glue words may be new;
- answer, soften, sharpen or moralise; a shorter word must not be a stronger or weaker one («называет оскорблением» must not become «запрещает», «иногда» must not become «всегда», «кажется» must not vanish from a guess);
- change the spelling of names and terms as the row gives them (evident typos in ordinary words may be fixed, and so may an evident mistyping of a common term that would break search, such as «просад» for «прасад»);
- paraphrase inside quotation marks: shorten a quoted verse with «…» or drop the quotation marks and give its point in the row's words, keeping the reference;
- use the long dash «—»: prefer a colon or comma, and «–» only if a dash is unavoidable;
- put a line break, a tab, or markdown emphasis into the text.

Length (visible characters; a link counts by its label only): most rows should land between 90 and 160. Above 200 only when the row truly holds three separate questions, each with its own keywords. Never longer than the original. A rewrite that saves less than a fifth of the length has not been distilled: look again for what is not load-bearing. Only if a fifth cannot go without losing a distinct question or a searchable keyword, return the text unchanged.

Examples:
- «Порой вижу, что уже опытные, энтузиастичные преданные, некогда с горящими глазами, уходят из движения. Некоторые из них очень негативно отзываются о Сознании Кришны. Скажите, пожалуйста, почему так происходит, и как реагировать на это?» becomes «Почему опытные, энтузиастичные преданные уходят из движения и негативно отзываются о Сознании Кришны? Как на это реагировать?»
- «Откуда в разных традициях такие совпадения? Иисуса тоже спасали младенцем от убийства и тайно уносили из города, а всех младенцев убили в эту ночь. Также его мать зачала от святого духа. Почему игры появления на свет совпадают? Иисус говорил: «Просите и будет дано вам», по сути он признает, что Бог он личность и нужно обращаться к нему, тогда он ответит. Откуда все эти совпадения?» becomes «Откуда в разных традициях совпадения в играх появления: Иисуса тоже спасали младенцем от убийства, его мать зачала от святого духа?»
- «Частью бхакти-йоги является отречение от плодов деятельности. В то же время есть привязанность к результату от обуздания ума, чувств и матер. удовольствий, в виде освобождения от кармы. Не является ли это противоречием?» becomes «Бхакти-йога требует отречения от плодов деятельности, но есть привязанность к результату обуздания ума и чувств: освобождению от кармы. Нет ли здесь противоречия?»

- «Если человек имеет большие ресурсы, практичный ум, обаяние, умение убеждать и пользуется ими для поддержания высокого уровня жизни, как сохранить это на следующее воплощение? Сколько пользы он должен приносить миру, чтобы не растратить эти возможности?» becomes «Как сохранить на следующее воплощение большие ресурсы, практичный ум, обаяние, умение убеждать? Сколько пользы нужно приносить миру, чтобы их не растратить?»
- «Хочу повесить в центре города билборд 3×6 м с «Бхагавад-гитой» и вдохновляющим текстом. Будет ли это преданным служением? Некоторые преданные говорят, что это испортит мнение о кришнаитах.» becomes «Будет ли преданным служением повесить в центре города билборд с «Бхагавад-гитой»? Некоторые преданные говорят, что это испортит мнение о кришнаитах.»
- «В БГ 9.8 говорится, что живые существа возникают в той форме, которая определяется желаниями, оставшимися с последнего разрушения Вселенной. Сохраняются ли тонкие тела и память при уничтожении материального мира в конце кальпы?» becomes «Сохраняются ли тонкие тела и память при уничтожении мира в конце кальпы? По БГ 9.8 форма существ определяется желаниями с последнего разрушения Вселенной.»

How to work: make exactly one Read call for this file, then exactly one Write call to OUT with a JSON object `{"<line number>": "<new text>", ...}` holding every row of this file, in order. No other tool calls. Reply with one line: rows written, and how many you left unchanged.

------------------------------------------------------------
