# Answer review (Claude agents: two Sonnet reviewers per answer, doubtful items decided by Opus; not a person): test-gemma4-26b-c50

For each answer below, tick **one box per question** (replace `[ ]` with `[x]`) and,
if useful, a short note on the line that starts with Note. Skip nothing you have started: an item is
either untouched or fully answered. The order is random; the sheet does not say why an
item was picked. Check `navigator eval review-status --sheet <this file>` at any time.

- **Is the answer right?** Judge it against the texts shown, as a careful reader of the
  AI Act would. "Incomplete" means right but missing something the texts say.
- **Is every statement supported?** Each sentence must be backed by the passage its
  `[n]` points to, not just by some passage.
- **Is the golden-set label right?** The golden set was written by a model; this asks
  whether its expected provisions are the ones that answer the question.

---

## 1. qa-0164 (it, recital)

<!-- id: qa-0164 -->

**Question:** Quali fattori vengono considerati quando si decide l'entità di una multa per la violazione delle regole?

**Answer:**

> Per decidere se applicare una multa e stabilirne l'importo, vengono valutate tutte le circostanze specifiche del caso [1][2][3][4][5][6][7][8]. Tra i fattori considerati ci sono la natura, la gravità, la durata della violazione e le sue conseguenze, insieme alla finalità del sistema di IA e al danno subito dalle persone [3]. Si tiene conto anche del carattere doloso o colposo dell'infrazione [2], del grado di cooperazione con le autorità [8] e di come queste siano venute a conoscenza della violazione [6]. Vengono inoltre analizzate le dimensioni e il fatturato dell'operatore [5], eventuali benefici finanziari ottenuti [1] e se siano già state applicate sanzioni per la stessa o altre violazioni [4][7].

**Passages the answer cites**

- **[1] Art. 99, par. 7, lett. e)**

> eventuali altri fattori aggravanti o attenuanti applicabili alle circostanze del caso, ad esempio i benefici finanziari conseguiti o le perdite evitate, direttamente o indirettamente, quale conseguenza della violazione;

- **[2] Art. 99, par. 7, lett. i)**

> il carattere doloso o colposo della violazione;

- **[3] Art. 99, par. 7, lett. a)**

> la natura, la gravità e la durata della violazione e delle sue conseguenze, tenendo in considerazione la finalità del sistema di IA, nonché, ove opportuno, il numero di persone interessate e il livello del danno da esse subito;

- **[4] Art. 99, par. 7, lett. c)**

> se altre autorità hanno già applicato sanzioni amministrative pecuniarie allo stesso operatore per violazioni di altre disposizioni del diritto dell'Unione o nazionale, qualora tali violazioni derivino dalla stessa attività o omissione che costituisce una violazione pertinente del presente regolamento;

- **[5] Art. 99, par. 7, lett. d)**

> le dimensioni, il fatturato annuo e la quota di mercato dell'operatore che ha commesso la violazione;

- **[6] Art. 99, par. 7, lett. h)**

> il modo in cui le autorità nazionali competenti sono venute a conoscenza della violazione, in particolare se e in che misura è stata notificata dall'operatore;

- **[7] Art. 99, par. 7, lett. b)**

> se altre autorità di vigilanza del mercato hanno già applicato sanzioni amministrative pecuniarie allo stesso operatore per la stessa violazione;

- **[8] Art. 99, par. 7, lett. f)**

> il grado di cooperazione con le autorità nazionali competenti al fine di porre rimedio alla violazione e attenuarne i possibili effetti negativi;

**Provisions the golden set expects**

- **Considerando 168**

> Il rispetto del presente regolamento dovrebbe essere reso esecutivo mediante l'imposizione di sanzioni e di altre misure di esecuzione. Gli Stati membri dovrebbero adottare tutte le misure necessarie per assicurare l'attuazione delle disposizioni di cui al presente regolamento, anche stabilendo sanzioni effettive, proporzionate e dissuasive in caso di violazione, anche nel rispetto del principio ne bis in idem. Al fine di rafforzare e armonizzare le sanzioni amministrative in caso di violazione del presente regolamento, è opportuno stabilire limiti massimi per la fissazione delle sanzioni amministrative pecuniarie per talune violazioni specifiche. Nel valutare l'importo delle sanzioni amministrative pecuniarie, gli Stati membri dovrebbero, in ogni singolo caso, tenere conto di tutte le circostanze pertinenti della situazione specifica, in particolare, della natura, della gravità e della durata della violazione e delle sue conseguenze e delle dimensioni del fornitore, in particolare se si tratta di una PMI, compresa una start-up. Il Garante europeo della protezione dei dati dovrebbe disporre del potere di infliggere sanzioni pecuniarie alle istituzioni, alle agenzie e agli organismi dell'Unione che rientrano nell'ambito di applicazione del presente regolamento.

**Is the answer right?**

- [ ] correct and complete
- [x] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [x] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Answer correctly draws on Art. 99(7) but omits (g) degree of responsibility given technical and organisational measures and (j) action taken to mitigate harm. Golden only lists Recital 168, while Art. 99(7) is the operative list of factors.

---

## 2. qa-0067 (en, factual)

<!-- id: qa-0067 -->

**Question:** Does the law apply to AI tools used to manage the logistics and administration of a political campaign?

**Answer:**

> No, the law does not classify AI systems used to organize, optimize, or structure political campaigns from an administrative or logistical point of view as high-risk [2]. These specific tools are excluded from the high-risk classification for AI systems intended to influence election outcomes or voting behavior [1][2].

**Passages the answer cites**

- **[1] Recital 62**

> Without prejudice to the rules provided for in Regulation (EU) 2024/900 of the European Parliament and of the Council , and in order to address the risks of undue external interference with the right to vote enshrined in Article 39 of the Charter, and of adverse effects on democracy and the rule of law, AI systems intended to be used to influence the outcome of an election or referendum or the voting behaviour of natural persons in the exercise of their vote in elections or referenda should be classified as high-risk AI systems with the exception of AI systems whose output natural persons are not directly exposed to, such as tools used to organise, optimise and structure political campaigns from an administrative and logistical point of view.

- **[2] Annex III, point 8**

> Administration of justice and democratic processes:
> (a) AI systems intended to be used by a judicial authority or on their behalf to assist a judicial authority in researching and interpreting facts and the law and in applying the law to a concrete set of facts, or to be used in a similar way in alternative dispute resolution;
> (b) AI systems intended to be used for influencing the outcome of an election or referendum or the voting behaviour of natural persons in the exercise of their vote in elections or referenda. This does not include AI systems to the output of which natural persons are not directly exposed, such as tools used to organise, optimise or structure political campaigns from an administrative or logistical point of view.

**Provisions the golden set expects**

- **Annex III, point 8(b)**

> (from aia/anx_III/pt_8)
> Administration of justice and democratic processes:
> (a) AI systems intended to be used by a judicial authority or on their behalf to assist a judicial authority in researching and interpreting facts and the law and in applying the law to a concrete set of facts, or to be used in a similar way in alternative dispute resolution;
> (b) AI systems intended to be used for influencing the outcome of an election or referendum or the voting behaviour of natural persons in the exercise of their vote in elections or referenda. This does not include AI systems to the output of which natural persons are not directly exposed, such as tools used to organise, optimise or structure political campaigns from an administrative or logistical point of view.

**Is the answer right?**

- [ ] correct and complete
- [x] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Correct that such tools fall outside the Annex III point 8(b) high-risk category, but the opening 'No' to 'does the law apply' overreaches (only high-risk classification is excluded) and the answer drops the condition that natural persons are not directly exposed to the output. Golden Annex III 8(b) is right; Recital 62 says the same.

---

## 3. qa-0162 (it, factual)

<!-- id: qa-0162 -->

**Question:** Quali informazioni tecniche devo fornire riguardo alla fase di addestramento del mio modello?

**Answer:**

> I fornitori di modelli di IA per finalità generali devono redigere e mantenere aggiornata una documentazione tecnica che includa informazioni sul processo di addestramento e i risultati della sua valutazione [5]. Questa documentazione deve contenere le specifiche di progettazione, le metodologie e le tecniche di addestramento, oltre alle scelte progettuali e alle motivazioni formulate [1]. È necessario fornire dettagli sulle risorse computazionali utilizzate, come il tempo di addestramento e il numero di operazioni in virgola mobile [2]. Inoltre, occorre descrivere i dati usati per l'addestramento, la prova e la convalida, specificando il tipo, la provenienza, le metodologie di organizzazione e i metodi per rilevare distorsioni o fonti inadeguate [3]. Se il consumo energetico non è noto, può essere basato sulle informazioni relative alle risorse computazionali utilizzate [7].

**Passages the answer cites**

- **[1] Allegato XI, Sezione 1, punto 2, lett. b)**

> le specifiche di progettazione del modello e del processo di addestramento, comprese le metodologie e le tecniche di addestramento, le principali scelte progettuali, comprese le motivazioni e le ipotesi formulate; gli aspetti che il modello è progettato per ottimizzare e la pertinenza dei diversi parametri, se del caso;

- **[2] Allegato XI, Sezione 1, punto 2, lett. d)**

> le risorse computazionali utilizzate per addestrare il modello (ad esempio il numero di operazioni in virgola mobile), il tempo di addestramento e altri dettagli pertinenti relativi all'addestramento;

- **[3] Allegato XI, Sezione 1, punto 2, lett. c)**

> informazioni sui dati utilizzati per l'addestramento, la prova e la convalida, se del caso, compresi il tipo e la provenienza dei dati e le metodologie di organizzazione (ad esempio pulizia, filtraggio, ecc.), il numero di punti di dati, la loro portata e le principali caratteristiche; il modo in cui i dati sono stati ottenuti e selezionati e tutte le altre misure per rilevare l'inadeguatezza delle fonti di dati e i metodi per rilevare distorsioni identificabili, se del caso;

- **[5] Art. 53, par. 1, lett. a)**

> redigono e mantengono aggiornata la documentazione tecnica del modello, compresi il processo di addestramento e prova e i risultati della sua valutazione, che contiene almeno le informazioni di cui all'allegato XI affinché possa essere trasmessa, su richiesta, all'ufficio per l'IA e alle autorità nazionali competenti;

- **[7] Allegato XI, Sezione 1, punto 2**

> Una descrizione dettagliata degli elementi del modello di cui al punto 1 e informazioni pertinenti sul processo di sviluppo, compresi gli elementi seguenti:
> Per quanto riguarda la lettera e), se il consumo energetico del modello non è noto, il consumo energetico può basarsi su informazioni relative alle risorse computazionali utilizzate.
> i mezzi tecnici (ad esempio istruzioni per l'uso, infrastruttura, strumenti) necessari per integrare il modello di IA per finalità generali nei sistemi di IA;
> le specifiche di progettazione del modello e del processo di addestramento, comprese le metodologie e le tecniche di addestramento, le principali scelte progettuali, comprese le motivazioni e le ipotesi formulate; gli aspetti che il modello è progettato per ottimizzare e la pertinenza dei diversi parametri, se del caso;
> informazioni sui dati utilizzati per l'addestramento, la prova e la convalida, se del caso, compresi il tipo e la provenienza dei dati e le metodologie di organizzazione (ad esempio pulizia, filtraggio, ecc.), il numero di punti di dati, la loro portata e le principali caratteristiche; il modo in cui i dati sono stati ottenuti e selezionati e tutte le altre misure per rilevare l'inadeguatezza delle fonti di dati e i metodi per rilevare distorsioni identificabili, se del caso;
> le risorse computazionali utilizzate per addestrare il modello (ad esempio il numero di operazioni in virgola mobile), il tempo di addestramento e altri dettagli pertinenti relativi all'addestramento;
> il consumo energetico noto o stimato del modello.

**Provisions the golden set expects**

- **Allegato XI, Sezione 1, punto 2, lett. d)**

> le risorse computazionali utilizzate per addestrare il modello (ad esempio il numero di operazioni in virgola mobile), il tempo di addestramento e altri dettagli pertinenti relativi all'addestramento;

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [x] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Answer accurately covers Annex XI s.1 point 2 (b) design/training methods, (c) training data, (d) compute and the energy note, via Art. 53(1)(a); it assumes a GPAI model, which is reasonable but not stated by the question. Golden lists only point 2(d) (compute) although (b) and (c) equally answer a question about training information.

---

## 4. qa-0099 (it, factual)

<!-- id: qa-0099 -->

**Question:** Come possono i singoli Stati membri organizzare degli ambienti di prova per testare le tecnologie di intelligenza artificiale?

**Answer:**

> Gli Stati membri devono assicurare che le loro autorità competenti istituiscano almeno uno spazio di sperimentazione normativa per l'IA a livello nazionale, operativo entro il 2 agosto 2027 [2]. Tale obbligo può essere soddisfatto partecipando a uno spazio di sperimentazione già esistente, purché garantisca un livello di copertura nazionale equivalente [2]. È inoltre possibile istituire spazi di sperimentazione aggiuntivi a livello regionale o locale, oppure in modo congiunto con le autorità di altri Stati membri [2][5]. Le autorità competenti devono assegnare risorse sufficienti per operare in modo efficace e possono consentire il coinvolgimento di altri attori dell'ecosistema dell'IA [3].

**Passages the answer cites**

- **[2] Art. 57, par. 1**

> Gli Stati membri provvedono affinché le loro autorità competenti istituiscano almeno uno spazio di sperimentazione normativa per l'IA a livello nazionale, che sia operativo entro il 2 agosto 2027. Tale spazio di sperimentazione può essere inoltre istituito congiuntamente con le autorità competenti di altri Stati membri. La Commissione può fornire assistenza tecnica, consulenza e strumenti per l'istituzione e il funzionamento degli spazi di sperimentazione normativa per l'IA.
> L'obbligo di cui al primo comma può essere soddisfatto anche partecipando a uno spazio di sperimentazione esistente nella misura in cui tale partecipazione fornisca un livello equivalente di copertura nazionale per gli Stati membri partecipanti.

- **[3] Art. 57, par. 4**

> Gli Stati membri provvedono affinché le autorità competenti di cui ai paragrafi 1 e 2 assegnino risorse sufficienti per conformarsi al presente articolo in maniera efficace e tempestiva. Se del caso, le autorità nazionali competenti cooperano con altre autorità pertinenti e possono consentire il coinvolgimento di altri attori all'interno dell'ecosistema dell'IA. Il presente articolo lascia impregiudicati gli altri spazi di sperimentazione normativa istituiti a norma del diritto dell'Unione o nazionale. Gli Stati membri garantiscono un livello adeguato di cooperazione tra le autorità che controllano tali altri spazi di sperimentazione e le autorità nazionali competenti.

- **[5] Art. 57, par. 2**

> Possono essere altresì istituiti ulteriori spazi di sperimentazione normativa per l'IA a livello regionale o locale, o congiuntamente con le autorità competenti di altri Stati membri.

**Provisions the golden set expects**

- **Art. 57, par. 1**

> Gli Stati membri provvedono affinché le loro autorità competenti istituiscano almeno uno spazio di sperimentazione normativa per l'IA a livello nazionale, che sia operativo entro il 2 agosto 2027. Tale spazio di sperimentazione può essere inoltre istituito congiuntamente con le autorità competenti di altri Stati membri. La Commissione può fornire assistenza tecnica, consulenza e strumenti per l'istituzione e il funzionamento degli spazi di sperimentazione normativa per l'IA.
> L'obbligo di cui al primo comma può essere soddisfatto anche partecipando a uno spazio di sperimentazione esistente nella misura in cui tale partecipazione fornisca un livello equivalente di copertura nazionale per gli Stati membri partecipanti.

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [x] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [opus] Every statement matches Art. 57(1), (2) and (4). The question asks how Member States may organise sandboxes, and Art. 57(2) (additional regional or local sandboxes) is one of those options, so the golden entry with only Art. 57(1) is incomplete.

---

## 5. qa-0096 (it, factual)

<!-- id: qa-0096 -->

**Question:** È possibile condividere dati riservati con le autorità di regolamentazione di paesi extra-UE?

**Answer:**

> Sì, la Commissione e gli Stati membri possono scambiare informazioni riservate con le autorità di regolamentazione di paesi terzi [1]. Questo scambio è possibile solo se necessario e nel rispetto delle disposizioni degli accordi internazionali e commerciali vigenti [1]. Inoltre, devono essere conclusi accordi di riservatezza, bilaterali o multilaterali, che garantiscano un livello di riservatezza adeguato [1].

**Passages the answer cites**

- **[1] Art. 78, par. 5**

> La Commissione e gli Stati membri possono scambiare, ove necessario e conformemente alle pertinenti disposizioni degli accordi internazionali e commerciali, informazioni riservate con le autorità di regolamentazione dei paesi terzi con i quali abbiano concluso accordi di riservatezza, bilaterali o multilaterali, che garantiscano un livello di riservatezza adeguato.

**Provisions the golden set expects**

- **Art. 78, par. 5**

> La Commissione e gli Stati membri possono scambiare, ove necessario e conformemente alle pertinenti disposizioni degli accordi internazionali e commerciali, informazioni riservate con le autorità di regolamentazione dei paesi terzi con i quali abbiano concluso accordi di riservatezza, bilaterali o multilaterali, che garantiscano un livello di riservatezza adeguato.

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Art. 78(5) is stated faithfully, including the conditions (where necessary, per international and trade agreements, confidentiality agreements with the third country). Golden label matches.

---

## 6. qa-0202 (it, unanswerable)

<!-- id: qa-0202 -->

**Question:** Qual è la procedura pratica e i moduli da compilare per richiedere l'accreditamento come organismo di valutazione della conformità?

**Answer:**

> La domanda di notifica deve essere accompagnata da una descrizione delle attività di valutazione della conformità, dei moduli utilizzati e dei tipi di sistemi di IA per i quali l'organismo dichiara di essere competente [1]. È inoltre necessario allegare un certificato di accreditamento rilasciato da un organismo nazionale, se disponibile [1]. Se non è possibile fornire tale certificato, l'organismo deve fornire all'autorità di notifica tutte le prove documentali necessarie per verificare la sua conformità ai requisiti [7]. Devono essere aggiunti anche i documenti validi relativi alle designazioni già esistenti dell'organismo ai sensi di altre normative di armonizzazione dell'Unione [1]. Per gli organismi già designati secondo tali normative, è disponibile una procedura di domanda unica e di valutazione unificata, a condizione che la normativa pertinente lo preveda [3].

**Passages the answer cites**

- **[1] Art. 29, par. 2**

> La domanda di notifica è accompagnata da una descrizione delle attività di valutazione della conformità, del modulo o dei moduli di valutazione della conformità e dei tipi di sistemi di IA per i quali tale organismo di valutazione della conformità dichiara di essere competente, nonché da un certificato di accreditamento, se disponibile, rilasciato da un organismo nazionale di accreditamento che attesti che l'organismo di valutazione della conformità è conforme ai requisiti di cui all'articolo 31.
> Sono aggiunti documenti validi relativi alle designazioni esistenti dell'organismo notificato richiedente ai sensi di qualsiasi altra normativa di armonizzazione dell'Unione.

- **[3] Art. 28, par. 8**

> Le autorità di notifica designate ai sensi del presente regolamento responsabili dei sistemi di IA disciplinati dalla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, garantiscono che l'organismo di valutazione della conformità che presenta domanda di designazione sia ai sensi del presente regolamento sia ai sensi della normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, abbia la possibilità di presentare un'unica domanda e di essere sottoposto a una procedura di valutazione unificata per essere designato ai sensi del presente regolamento e della normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, qualora la pertinente normativa di armonizzazione dell'Unione preveda tale procedura di domanda unica e di valutazione unificata. A tal fine, le autorità di notifica designate ai sensi del presente regolamento e quelle designate ai sensi della normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, cooperano nelle loro valutazioni.
> La procedura di domanda unica e di valutazione unificata di cui al presente paragrafo è messa a disposizione anche degli organismi notificati già designati ai sensi della normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, quando tali organismi notificati presentano domanda di designazione a norma del presente regolamento, a condizione che la pertinente normativa di armonizzazione dell'Unione preveda tale procedura.
> Un organismo di valutazione della conformità designato ai sensi di più di un elemento della normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, deve presentare una sola domanda per essere designato a norma del presente regolamento. Una designazione a norma del presente regolamento si applica a tutta la normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, per la quale è designato l'organismo di valutazione della conformità.
> La procedura di domanda unica e di valutazione unificata evita inutili duplicazioni, è basata sulle procedure di designazione esistenti conformemente alla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, e garantisce la conformità ai requisiti relativi agli organismi notificati previsti sia conformemente al presente regolamento sia alla pertinente normativa di armonizzazione dell'Unione.

- **[7] Art. 29, par. 3**

> Qualora non possa fornire un certificato di accreditamento, l'organismo di valutazione della conformità interessato fornisce all'autorità di notifica tutte le prove documentali necessarie per la verifica, il riconoscimento e il monitoraggio periodico della sua conformità ai requisiti di cui all'articolo 31.

**Provisions the golden set expects**

None: the golden set marks this question as not answered by the texts.

**Is the answer right?**

- [ ] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [x] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [ ] yes
- [x] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [opus] The texts give no practical procedure or forms for accreditation, which national accreditation bodies grant outside the AI Act. Art. 29 covers only the separate application for notification, so the answer presents it as an answer to a different question. It also stretches Art. 28(8), which is limited to Annex I Section A legislation, to 'tali normative' (any harmonisation legislation).

---

## 7. qa-0154 (it, factual)

<!-- id: qa-0154 -->

**Question:** Quali informazioni devo fornire riguardo alle funzioni del mio modello di intelligenza artificiale?

**Answer:**

> In base alla documentazione tecnica, devi fornire una descrizione generale del modello che includa i compiti che esso è destinato a eseguire [1]. Questa descrizione deve inoltre specificare il tipo e la natura dei sistemi di intelligenza artificiale in cui il modello può essere integrato [1][4]. Se fornisci informazioni ai fornitori a valle, devi includere anche i mezzi tecnici necessari per integrare il modello nei loro sistemi di IA [8].

**Passages the answer cites**

- **[1] Allegato XI, Sezione 1, punto 1**

> Una descrizione generale del modello di IA per finalità generali comprendente:
> a) i compiti che il modello è destinato a eseguire e il tipo e la natura dei sistemi di IA in cui può essere integrato;
> b) le politiche di utilizzo accettabili applicabili;
> c) la data di pubblicazione e i metodi di distribuzione;
> d) l'architettura e il numero di parametri;
> e) la modalità (ad esempio testo, immagine) e il formato degli input e degli output;
> f) la licenza.

- **[4] Allegato XII, punto 1**

> Una descrizione generale del modello di IA per finalità generali comprendente:
> a) i compiti che il modello è destinato a eseguire e il tipo e la natura dei sistemi di IA in cui può essere integrato;
> b) le politiche di utilizzo accettabili applicabili;
> c) la data di pubblicazione e i metodi di distribuzione;
> d) il modo in cui il modello interagisce o può essere utilizzato per interagire con hardware o software che non fanno parte del modello stesso, ove applicabile;
> e) le versioni del software pertinente relative all'uso del modello di IA per finalità generali, se del caso;
> f) l'architettura e il numero di parametri;
> g) la modalità (ad esempio testo, immagine) e il formato degli input e degli output;
> h) la licenza per il modello.

- **[8] Allegato XII, punto 2**

> Una descrizione degli elementi del modello e del processo relativo al suo sviluppo, compresi:
> a) i mezzi tecnici (ad esempio istruzioni per l'uso, infrastruttura, strumenti) necessari per integrare il modello di IA per finalità generali nei sistemi di IA;
> b) la modalità (ad esempio testo, immagine, ecc.) e il formato degli input e degli output e la loro dimensione massima (ad esempio, lunghezza della finestra contestuale, ecc.);
> c) informazioni sui dati utilizzati per l'addestramento, la prova e la convalida, se del caso, compresi il tipo e la provenienza dei dati e le metodologie di organizzazione.

**Provisions the golden set expects**

- **Allegato XI, Sezione 1, punto 1, lett. a)**

> (from aia/anx_XI/sec_1/pt_1)
> Una descrizione generale del modello di IA per finalità generali comprendente:
> a) i compiti che il modello è destinato a eseguire e il tipo e la natura dei sistemi di IA in cui può essere integrato;
> b) le politiche di utilizzo accettabili applicabili;
> c) la data di pubblicazione e i metodi di distribuzione;
> d) l'architettura e il numero di parametri;
> e) la modalità (ad esempio testo, immagine) e il formato degli input e degli output;
> f) la licenza.

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [x] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [opus] Statements match Annex XI s.1 pt 1(a), Annex XII pt 1(a) and pt 2(a). Annex XII pt 1(a) requires the same information for downstream providers, so a careful reader needs it as well as Annex XI pt 1(a).

---

## 8. qa-0095 (it, factual)

<!-- id: qa-0095 -->

**Question:** Chi si occupa di nominare gli enti che aiuteranno a testare i sistemi di intelligenza artificiale?

**Answer:**

> L'ufficio per l'IA può nominare esperti e revisori esterni indipendenti, oltre a esperti, squadre investigative e revisori delle autorità competenti degli Stati membri, previo accordo con l'autorità interessata, per ricevere assistenza nel monitoraggio della conformità [1]. Inoltre, la Commissione può decidere di nominare esperti indipendenti incaricati di effettuare valutazioni per proprio conto [7].

**Passages the answer cites**

- **[1] Art. 75a, par. 7**

> Al fine di ricevere assistenza nel monitoraggio dell'effettiva attuazione e della conformità alle pertinenti disposizioni del presente regolamento, così come consulenze o conoscenze specifiche nell'esercizio delle proprie competenze a norma dell'articolo 75, paragrafo 1, l'ufficio per l'IA può nominare esperti e revisori esterni indipendenti, nonché esperti, squadre investigative e revisori delle autorità competenti dello Stato membro, con l'accordo dell'autorità interessata. Le informazioni ottenute a seguito di tali azioni di monitoraggio sono condivise con le pertinenti autorità competenti degli Stati membri.

- **[7] Art. 92, par. 2**

> La Commissione può decidere di nominare esperti indipendenti incaricati di effettuare valutazioni per suo conto, anche provenienti dal gruppo di esperti scientifici istituito a norma dell'articolo 68. Gli esperti indipendenti nominati per tale compito soddisfano i criteri di cui all'articolo 68, paragrafo 2.

**Provisions the golden set expects**

- **Art. 84, par. 1**

> La Commissione designa una o più strutture di sostegno dell'Unione per la prova dell'IA per lo svolgimento dei compiti di cui all'articolo 21, paragrafo 6, del regolamento (UE) 2019/1020/nel settore dell'IA.

**Is the answer right?**

- [ ] correct and complete
- [ ] correct but incomplete
- [x] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [opus] Under Art. 84(1) the Commission designates the Union AI testing support structures. The answer cites Art. 75a(7) (AI Office experts for monitoring) and Art. 92(2) (independent evaluators), which back its statements but miss the point.

---

## 9. qa-0127 (it, factual)

<!-- id: qa-0127 -->

**Question:** Quali sono i compiti principali che il nostro rappresentante autorizzato deve svolgere per conto della nostra azienda?

**Answer:**

> Il rappresentante autorizzato è una persona fisica o giuridica stabilita nell'Unione che agisce in base a un mandato scritto per eseguire gli obblighi del regolamento per conto del fornitore [8]. Per i sistemi di IA ad alto rischio, deve verificare la redazione della documentazione tecnica e della dichiarazione di conformità UE [4], oltre a tenere a disposizione delle autorità i dati di contatto del fornitore e la documentazione tecnica per 10 anni [7]. Il rappresentante deve inoltre fornire su richiesta tutte le informazioni necessarie per dimostrare la conformità [6] e può fungere da interlocutore con le autorità competenti [1]. Infine, deve cooperare con le autorità in merito a qualsiasi azione intrapresa in relazione al sistema di IA [3].

**Passages the answer cites**

- **[1] Art. 22, par. 3**

> Il rappresentante autorizzato esegue i compiti specificati nel mandato ricevuto dal fornitore. Fornisce una copia del mandato alle autorità di vigilanza del mercato, su richiesta, in una delle lingue ufficiali delle istituzioni dell'Unione indicata dall'autorità competente. Ai fini del presente regolamento, il mandato consente al rappresentante autorizzato di eseguire i compiti seguenti:
> Il mandato consente al rappresentante autorizzato di fare da interlocutore, in aggiunta o in sostituzione del fornitore, con le autorità competenti per tutte le questioni relative al rispetto del presente regolamento.
> verificare che la dichiarazione di conformità UE di cui all’articolo 47 e la documentazione tecnica di cui all'articolo 11 siano state redatte e che il fornitore abbia eseguito un'appropriata procedura di valutazione della conformità;
> tenere a disposizione delle autorità competenti e delle autorità o degli organismi nazionali di cui all'articolo 74, paragrafo 10, per un periodo di 10 anni dopo la data di immissione sul mercato o di messa in servizio del sistema di IA ad alto rischio, i dati di contatto del fornitore che ha nominato il rappresentante autorizzato, una copia della dichiarazione di conformità UE di cui all’articolo 47, la documentazione tecnica e, se del caso, il certificato rilasciato dall'organismo notificato;
> fornire all'autorità competente, su richiesta motivata, tutte le informazioni e la documentazione, comprese quelle di cui alla lettera b) del presente comma, necessarie per dimostrare la conformità di un sistema di IA ad alto rischio ai requisiti di cui alla sezione 2, compreso l'accesso ai log, di cui all'articolo 12, paragrafo 1, generati automaticamente dal sistema di IA ad alto rischio nella misura in cui tali log sono sotto il controllo del fornitore;
> cooperare con le autoritàcompetenti, su richiesta motivata, in merito a qualsiasi azione intrapresa da queste ultime in relazione al sistema di IA ad alto rischio, in particolare per ridurre e attenuare i rischi posti dal sistema di IA ad alto rischio;
> ove applicabile, rispettare gli obblighi di registrazione di cui all'articolo 49, paragrafo 1, o, se la registrazione è effettuata dal fornitore stesso, garantire la correttezza delle informazioni di cui all'allegato VIII, sezione A, punto 3.

- **[3] Art. 22, par. 3, lett. d)**

> cooperare con le autoritàcompetenti, su richiesta motivata, in merito a qualsiasi azione intrapresa da queste ultime in relazione al sistema di IA ad alto rischio, in particolare per ridurre e attenuare i rischi posti dal sistema di IA ad alto rischio;

- **[4] Art. 22, par. 3, lett. a)**

> verificare che la dichiarazione di conformità UE di cui all’articolo 47 e la documentazione tecnica di cui all'articolo 11 siano state redatte e che il fornitore abbia eseguito un'appropriata procedura di valutazione della conformità;

- **[6] Art. 22, par. 3, lett. c)**

> fornire all'autorità competente, su richiesta motivata, tutte le informazioni e la documentazione, comprese quelle di cui alla lettera b) del presente comma, necessarie per dimostrare la conformità di un sistema di IA ad alto rischio ai requisiti di cui alla sezione 2, compreso l'accesso ai log, di cui all'articolo 12, paragrafo 1, generati automaticamente dal sistema di IA ad alto rischio nella misura in cui tali log sono sotto il controllo del fornitore;

- **[7] Art. 22, par. 3, lett. b)**

> tenere a disposizione delle autorità competenti e delle autorità o degli organismi nazionali di cui all'articolo 74, paragrafo 10, per un periodo di 10 anni dopo la data di immissione sul mercato o di messa in servizio del sistema di IA ad alto rischio, i dati di contatto del fornitore che ha nominato il rappresentante autorizzato, una copia della dichiarazione di conformità UE di cui all’articolo 47, la documentazione tecnica e, se del caso, il certificato rilasciato dall'organismo notificato;

- **[8] Art. 3, punto 5**

> «rappresentante autorizzato»: una persona fisica o giuridica ubicata o stabilita nell'Unione che ha ricevuto e accettato un mandato scritto da un fornitore di un sistema di IA o di un modello di IA per finalità generali al fine, rispettivamente, di adempiere ed eseguire per suo conto gli obblighi e le procedure stabiliti dal presente regolamento;

**Provisions the golden set expects**

- **Art. 54, par. 3**

> Il rappresentante autorizzato esegue i compiti specificati nel mandato ricevuto dal fornitore. Fornisce una copia del mandato all'ufficio per l'IA, su richiesta, in una delle lingue ufficiali delle istituzioni dell'Unione. Ai fini del presente regolamento, il mandato consente al rappresentante autorizzato di eseguire i compiti seguenti:
> a) verificare che la documentazione tecnica di cui all'allegato XI sia stata redatta e che tutti gli obblighi di cui all'articolo 53 e, se del caso, all'articolo 55 siano stati adempiuti dal fornitore;
> b) tenere a disposizione dell'ufficio per l'IA e delle autorità nazionali competenti una copia della documentazione tecnica di cui all'allegato XI per un periodo di 10 anni dalla data in cui il modello di IA per finalità generali è stato immesso sul mercato e i dati di contatto del fornitore che ha nominato il rappresentante autorizzato;
> c) fornire all'ufficio per l'IA, su richiesta motivata, tutte le informazioni e la documentazione, comprese quelle di cui alla lettera b), necessarie per dimostrare la conformità agli obblighi di cui al presente capo;
> d) cooperare con l'ufficio per l'IA e le autorità competenti, su richiesta motivata, in qualsiasi azione intrapresa da queste ultime in relazione al modello di IA per finalità generali, anche quando il modello è integrato nei sistemi di IA immessi sul mercato o messi in servizio nell'Unione.

**Is the answer right?**

- [ ] correct and complete
- [x] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [x] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Question does not say whether the company provides a high-risk system or a GPAI model. Answer covers only Art. 22(3) (high-risk) without flagging the ambiguity or Art. 54(3) for GPAI models, and omits the registration duty in Art. 22(3)(e). Golden covers only Art. 54(3), but Art. 22(3) answers equally.

---

## 10. qa-0050 (en, factual)

<!-- id: qa-0050 -->

**Question:** How should authorities manage the process of deciding which organizations can act as conformity assessment bodies to avoid conflicts of interest?

**Answer:**

> Each Member State must designate or establish at least one notifying authority responsible for the assessment, designation, notification, and monitoring of conformity assessment bodies [4]. These notifying authorities must be organized and operated to safeguard the objectivity and impartiality of their activities and to ensure no conflict of interest arises with conformity assessment bodies [1]. To prevent conflicts, the authorities must be organized so that the people making decisions about notifying these bodies are different from the people who carried out the assessment of those bodies [3].

**Passages the answer cites**

- **[1] Art. 28(3)**

> Notifying authorities shall be established, organised and operated in such a way that no conflict of interest arises with conformity assessment bodies, and that the objectivity and impartiality of their activities are safeguarded.

- **[3] Art. 28(4)**

> Notifying authorities shall be organised in such a way that decisions relating to the notification of conformity assessment bodies are taken by competent persons different from those who carried out the assessment of those bodies.

- **[4] Art. 28(1)**

> Each Member State shall designate or establish at least one notifying authority responsible for setting up and carrying out the necessary procedures for the assessment, designation and notification of conformity assessment bodies and for their monitoring. Those procedures shall be developed in cooperation between the notifying authorities of all Member States.

**Provisions the golden set expects**

- **Art. 28(4)**

> Notifying authorities shall be organised in such a way that decisions relating to the notification of conformity assessment bodies are taken by competent persons different from those who carried out the assessment of those bodies.

**Is the answer right?**

- [ ] correct and complete
- [x] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [x] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Answer correctly uses Art. 28(1), (3), (4) but omits Art. 28(5), which bars notifying authorities from offering activities of conformity assessment bodies or commercial/competitive consultancy, a direct conflict-of-interest safeguard. Golden lists only par. 4, while par. 3 (no conflict of interest) and par. 5 also answer.

---

## 11. qa-0100 (it, factual)

<!-- id: qa-0100 -->

**Question:** Quali enti fanno parte stabilmente del forum consultivo?

**Answer:**

> Gli enti che sono membri permanenti del forum consultivo sono l'Agenzia per i diritti fondamentali, l'ENISA, il Comitato europeo di normazione (CEN), il Comitato europeo di normazione elettrotecnica (CENELEC) e l'Istituto europeo per le norme di telecomunicazione (ETSI) [1].

**Passages the answer cites**

- **[1] Art. 67, par. 5**

> L'Agenzia per i diritti fondamentali, l'ENISA, il Comitato europeo di normazione (CEN), il Comitato europeo di normazione elettrotecnica (CENELEC) e l'Istituto europeo per le norme di telecomunicazione (ETSI) sono membri permanenti del forum consultivo.

**Provisions the golden set expects**

- **Art. 67, par. 5**

> L'Agenzia per i diritti fondamentali, l'ENISA, il Comitato europeo di normazione (CEN), il Comitato europeo di normazione elettrotecnica (CENELEC) e l'Istituto europeo per le norme di telecomunicazione (ETSI) sono membri permanenti del forum consultivo.

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Art. 67(5) lists exactly these five permanent members; the answer reproduces it.

---

## 12. qa-0008 (en, factual)

<!-- id: qa-0008 -->

**Question:** How are notified bodies required to ensure they remain unbiased and neutral during their work?

**Answer:**

> Notified bodies must be organized and operated to protect the independence, objectivity, and impartiality of their activities [1]. They are required to document and implement specific structures and procedures to promote and apply these principles of impartiality across their entire organization, personnel, and assessment activities [1]. Additionally, their organizational structure, reporting lines, and allocation of responsibilities must be designed to ensure confidence in their performance and assessment results [4].

**Passages the answer cites**

- **[1] Art. 31(6)**

> Notified bodies shall be organised and operated so as to safeguard the independence, objectivity and impartiality of their activities. Notified bodies shall document and implement a structure and procedures to safeguard impartiality and to promote and apply the principles of impartiality throughout their organisation, personnel and assessment activities.

- **[4] Art. 31(3)**

> The organisational structure, allocation of responsibilities, reporting lines and operation of notified bodies shall ensure confidence in their performance, and in the results of the conformity assessment activities that the notified bodies conduct.

**Provisions the golden set expects**

- **Art. 31(6)**

> Notified bodies shall be organised and operated so as to safeguard the independence, objectivity and impartiality of their activities. Notified bodies shall document and implement a structure and procedures to safeguard impartiality and to promote and apply the principles of impartiality throughout their organisation, personnel and assessment activities.

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [x] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Art. 31(6) answers the question as asked, and Art. 31(3) is a fair addition. Art. 31(4) (independence from the provider and competitors) and Art. 31(5) (no involvement in design or consultancy) also concern impartiality and are missing from the golden set and the answer.

---

## 13. qa-0082 (en, recital)

<!-- id: qa-0082 -->

**Question:** If we have already sold one version of our high-risk AI system, can we keep selling the same model without meeting the new requirements immediately?

**Answer:**

> Yes, if at least one individual unit of a high-risk AI system has been lawfully placed on the market or put into service before the specified date, other units of the same type and model may continue to be sold [1]. These additional units are subject to a grace period and may be made available on the Union market without additional obligations or certification, provided the design of the high-risk AI system remains unchanged [1]. The decisive factor for this grace period is the date on which the very first unit of that specific type and model was placed on the market or put into service [1]. Note that this explanation is based on Recital 39, which is not binding [1].

**Passages the answer cites**

- **[1] Digital Omnibus on AI, Recital 39**

> To provide sufficient time for providers of high-risk AI systems and to clarify rules applicable to the AI systems already placed on the market or put into service before the relevant provisions of Regulation (EU) 2024/1689 apply, it is appropriate to clarify the scope of the grace period provided in Article 111(2) of that Regulation.
> For the purpose of that Article 111(2), the grace period should apply where the type and model of AI system has already been placed on the market.
> This means that if at least one individual unit of the high-risk AI system has been lawfully placed on the market or put into service before the date specified in Article 111(2), other individual units of the same type and model of high-risk AI system are subject to the grace period provided in that Article 111(2) and thus may continue to be placed on the market, made available or put into service on the Union market without any additional obligations, requirements or the need for additional certification, as long as the design of that high-risk AI system remains unchanged.
> For the purposes of the application of the grace period provided in Article 111(2), the decisive factor is the date on which the first unit of that type and model of high-risk AI system was placed on the market or put into service on the Union market for the first time.
> Any significant change to the design of that AI system after the date specified in Article 111(2) should trigger the obligation of the provider to fully comply with all relevant provisions of that Regulation applicable to high-risk AI systems, including the conformity assessment requirements.

**Provisions the golden set expects**

- **Digital Omnibus on AI, Recital 39**

> To provide sufficient time for providers of high-risk AI systems and to clarify rules applicable to the AI systems already placed on the market or put into service before the relevant provisions of Regulation (EU) 2024/1689 apply, it is appropriate to clarify the scope of the grace period provided in Article 111(2) of that Regulation.
> For the purpose of that Article 111(2), the grace period should apply where the type and model of AI system has already been placed on the market.
> This means that if at least one individual unit of the high-risk AI system has been lawfully placed on the market or put into service before the date specified in Article 111(2), other individual units of the same type and model of high-risk AI system are subject to the grace period provided in that Article 111(2) and thus may continue to be placed on the market, made available or put into service on the Union market without any additional obligations, requirements or the need for additional certification, as long as the design of that high-risk AI system remains unchanged.
> For the purposes of the application of the grace period provided in Article 111(2), the decisive factor is the date on which the first unit of that type and model of high-risk AI system was placed on the market or put into service on the Union market for the first time.
> Any significant change to the design of that AI system after the date specified in Article 111(2) should trigger the obligation of the provider to fully comply with all relevant provisions of that Regulation applicable to high-risk AI systems, including the conformity assessment requirements.

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [x] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Recital 39 of the Omnibus is accurately paraphrased and flagged as non-binding. The operative rule is Art. 111(2) of the AI Act (applies only if the design is significantly changed), which the golden set omits.

---

## 14. qa-0097 (it, multi_hop)

<!-- id: qa-0097 -->

**Question:** Quali sono gli obiettivi delle norme che la Commissione chiede di sviluppare per garantire che i sistemi di IA ad alto rischio o i modelli per finalità generali rispettino le regole dell'Unione?

**Answer:**

> La Commissione specifica che le norme devono essere chiare, coerenti e allineate con le norme degli altri settori disciplinati dalla normativa di armonizzazione dell'Unione [1]. Queste norme devono mirare a garantire che i sistemi di IA ad alto rischio o i modelli di IA per finalità generale immessi sul mercato o messi in servizio nell'Unione soddisfino i relativi requisiti o obblighi previsti dal regolamento [1]. Inoltre, la Commissione richiede prodotti della normazione che possano agevolare la conformità congiunta e la presunzione di conformità ai requisiti e agli obblighi stabiliti [1].

**Passages the answer cites**

- **[1] Art. 40, par. 2**

> In conformità dell’articolo 10 del regolamento (UE) n, 1025/2012, la Commissione presenta senza indebito ritardo richieste di normazione riguardanti tutti i requisiti di cui alla sezione 2 del presente capo e, se del caso, richieste di normazione riguardanti gli obblighi di cui al capo V, sezioni 2 e 3, del presente regolamento. La richiesta di normazione chiede inoltre prodotti relativi a processi di comunicazione e documentazione intesi a migliorare le prestazioni dei sistemi di IA in termini di risorse, come la riduzione del consumo di energia e di altre risorse del sistema di IA ad alto rischio durante il suo ciclo di vita, e allo sviluppo efficiente sotto il profilo energetico dei modelli di IA per finalità generali. Nel preparare una richiesta di normazione, la Commissione consulta il consiglio per l'IA e i pertinenti portatori di interessi, compreso il forum consultivo.
> Nel presentare una richiesta di normazione alle organizzazioni europee di normazione, la Commissione specifica che le norme devono essere chiare, coerenti, anche con le norme elaborate nei vari settori per i prodotti disciplinati dalla vigente normativa di armonizzazione dell'Unione elencata nell'allegato I, e volte a garantire che i sistemi di IA ad alto rischio o i modelli di IA per finalità generali immessi sul mercato o messi in servizio nell'Unione soddisfino i pertinenti requisiti od obblighi di cui al presente regolamento.
> La Commissione chiede alle organizzazioni europee di normazione di dimostrare che si adoperano al massimo per conseguire gli obiettivi di cui al primo e al secondo comma del presente paragrafo conformemente all'articolo 24 del regolamento (UE) n, 1025/2012.
> Conformemente al regolamento (UE) n. 1025/2012 del Parlamento europeo e del Consiglio e senza indebito ritardo, la Commissione chiede alle organizzazioni europee di normazione di elaborare prodotti della normazione, comprese, se del caso, norme armonizzate, al fine di agevolare la conformità congiunta e la presunzione di conformità ai requisiti o agli obblighi di cui al capo III, sezioni 2 e 3, del presente regolamento e ai requisiti e agli obblighi pertinenti stabiliti nella normativa di armonizzazione dell'Unione elencata nell'allegato I del presente regolamento.

**Provisions the golden set expects**

- **Art. 40, par. 2**

> In conformità dell’articolo 10 del regolamento (UE) n, 1025/2012, la Commissione presenta senza indebito ritardo richieste di normazione riguardanti tutti i requisiti di cui alla sezione 2 del presente capo e, se del caso, richieste di normazione riguardanti gli obblighi di cui al capo V, sezioni 2 e 3, del presente regolamento. La richiesta di normazione chiede inoltre prodotti relativi a processi di comunicazione e documentazione intesi a migliorare le prestazioni dei sistemi di IA in termini di risorse, come la riduzione del consumo di energia e di altre risorse del sistema di IA ad alto rischio durante il suo ciclo di vita, e allo sviluppo efficiente sotto il profilo energetico dei modelli di IA per finalità generali. Nel preparare una richiesta di normazione, la Commissione consulta il consiglio per l'IA e i pertinenti portatori di interessi, compreso il forum consultivo.
> Nel presentare una richiesta di normazione alle organizzazioni europee di normazione, la Commissione specifica che le norme devono essere chiare, coerenti, anche con le norme elaborate nei vari settori per i prodotti disciplinati dalla vigente normativa di armonizzazione dell'Unione elencata nell'allegato I, e volte a garantire che i sistemi di IA ad alto rischio o i modelli di IA per finalità generali immessi sul mercato o messi in servizio nell'Unione soddisfino i pertinenti requisiti od obblighi di cui al presente regolamento.
> La Commissione chiede alle organizzazioni europee di normazione di dimostrare che si adoperano al massimo per conseguire gli obiettivi di cui al primo e al secondo comma del presente paragrafo conformemente all'articolo 24 del regolamento (UE) n, 1025/2012.
> Conformemente al regolamento (UE) n. 1025/2012 del Parlamento europeo e del Consiglio e senza indebito ritardo, la Commissione chiede alle organizzazioni europee di normazione di elaborare prodotti della normazione, comprese, se del caso, norme armonizzate, al fine di agevolare la conformità congiunta e la presunzione di conformità ai requisiti o agli obblighi di cui al capo III, sezioni 2 e 3, del presente regolamento e ai requisiti e agli obblighi pertinenti stabiliti nella normativa di armonizzazione dell'Unione elencata nell'allegato I del presente regolamento.

- **Allegato I**

> 2. direttiva 2009/48/CE del Parlamento europeo e del Consiglio, del 18 giugno 2009, sulla sicurezza dei giocattoli (GU L 170 del 30.6.2009, pag. 1);
> 3. direttiva 2013/53/UE del Parlamento europeo e del Consiglio, del 20 novembre 2013, relativa alle imbarcazioni da diporto e alle moto d'acqua e che abroga la direttiva 94/25/CE (GU L 354 del 28.12.2013, pag. 90);
> 4. direttiva 2014/33/UE del Parlamento europeo e del Consiglio, del 26 febbraio 2014, per l'armonizzazione delle legislazioni degli Stati membri relative agli ascensori e ai componenti di sicurezza per ascensori (GU L 96 del 29.3.2014, pag. 251);
> 5. direttiva 2014/34/UE del Parlamento europeo e del Consiglio, del 26 febbraio 2014, concernente l'armonizzazione delle legislazioni degli Stati membri relative agli apparecchi e sistemi di protezione destinati a essere utilizzati in atmosfera potenzialmente esplosiva (GU L 96 del 29.3.2014, pag. 309);
> 6. direttiva 2014/53/UE del Parlamento europeo e del Consiglio, del 16 aprile 2014, concernente l'armonizzazione delle legislazioni degli Stati membri relative alla messa a disposizione sul mercato di apparecchiature radio e che abroga la direttiva 1999/5/CE (GU L 153 del 22.5.2014, pag. 62);
> 7. direttiva 2014/68/UE del Parlamento europeo e del Consiglio, del 15 maggio 2014, concernente l'armonizzazione delle legislazioni degli Stati membri relative alla messa a disposizione sul mercato di attrezzature a pressione (GU L 189 del 27.6.2014, pag. 164);
> 8. regolamento (UE) 2016/424 del Parlamento europeo e del Consiglio, del 9 marzo 2016, relativo agli impianti a fune e che abroga la direttiva 2000/9/CE (GU L 81 del 31.3.2016, pag. 1);
> 9. regolamento (UE) 2016/425 del Parlamento europeo e del Consiglio, del 9 marzo 2016, sui dispositivi di protezione individuale e che abroga la direttiva 89/686/CEE del Consiglio (GU L 81 del 31.3.2016, pag. 51);
> 10. regolamento (UE) 2016/426 del Parlamento europeo e del Consiglio, del 9 marzo 2016, sugli apparecchi che bruciano carburanti gassosi e che abroga la direttiva 2009/142/CE (GU L 81 del 31.3.2016, pag. 99);
> 11. regolamento (UE) 2017/745 del Parlamento europeo e del Consiglio, del 5 aprile 2017, relativo ai dispositivi medici, che modifica la direttiva 2001/83/CE, il regolamento (CE) n, 178/2002 e il regolamento (CE) n, 1223/2009 e che abroga le direttive 90/385/CEE e 93/42/CEE del Consiglio (GU L 117 del 5.5.2017, pag. 1);
> 12. regolamento (UE) 2017/746 del Parlamento europeo e del Consiglio, del 5 aprile 2017, relativo ai dispositivi medico-diagnostici in vitro e che abroga la direttiva 98/79/CE e la decisione 2010/227/UE della Commissione (GU L 117 del 5.5.2017, pag. 176).
> 13. Regolamento (CE) n, 300/2008 del Parlamento europeo e del Consiglio, dell'11 marzo 2008, che istituisce norme comuni per la sicurezza dell'aviazione civile e che abroga il regolamento (CE) n, 2320/2002 (GU L 97 del 9.4.2008, pag. 72);
> 14. regolamento (UE) n, 168/2013 del Parlamento europeo e del Consiglio, del 15 gennaio 2013, relativo all'omologazione e alla vigilanza del mercato dei veicoli a motore a due o tre ruote e dei quadricicli (GU L 60 del 2.3.2013, pag. 52);
> 15. regolamento (UE) n, 167/2013 del Parlamento europeo e del Consiglio, del 5 febbraio 2013, relativo all'omologazione e alla vigilanza del mercato dei veicoli agricoli e forestali (GU L 60 del 2.3.2013, pag. 1);
> 16. direttiva 2014/90/UE del Parlamento europeo e del Consiglio, del 23 luglio 2014, sull'equipaggiamento marittimo e che abroga la direttiva 96/98/CE del Consiglio (GU L 257 del 28.8.2014, pag. 146);
> 17. direttiva (UE) 2016/797 del Parlamento europeo e del Consiglio, dell'11 maggio 2016, relativa all'interoperabilità del sistema ferroviario dell'Unione europea (GU L 138 del 26.5.2016, pag. 44);
> 18. regolamento (UE) 2018/858 del Parlamento europeo e del Consiglio, del 30 maggio 2018, relativo all'omologazione e alla vigilanza del mercato dei veicoli a motore e dei loro rimorchi, nonché dei sistemi, dei componenti e delle entità tecniche indi [...]

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Art. 40(2), second and fourth subparagraphs, give the stated objectives (clear, coherent, aligned with Annex I sector standards, ensure compliance; joint compliance and presumption of conformity). The Annex I entry in the golden set is only a reference list and not needed.

---

## 15. qa-0080 (en, recital)

<!-- id: qa-0080 -->

**Question:** What are the main goals and guiding principles behind the rules being set for high-risk AI systems?

**Answer:**

> The rules for high-risk AI systems aim to ensure a consistent and high level of protection for public interests regarding health, safety, and fundamental rights [1]. To achieve this, the rules follow a risk-based approach that tailors the type and content of requirements to the intensity and scope of the risks generated by AI systems [3]. These rules should be non-discriminatory, consistent with the Charter, and in line with the Union's international trade commitments [1]. Additionally, the rules should take into account the European Declaration on Digital Rights and Principles for the Digital Decade and the Ethics guidelines for trustworthy AI [1]. Note that the mentions of these guidelines and declarations are contained in recitals, which are not binding [1].

**Passages the answer cites**

- **[1] Recital 7**

> In order to ensure a consistent and high level of protection of public interests as regards health, safety and fundamental rights, common rules for high-risk AI systems should be established. Those rules should be consistent with the Charter, non-discriminatory and in line with the Union’s international trade commitments. They should also take into account the European Declaration on Digital Rights and Principles for the Digital Decade and the Ethics guidelines for trustworthy AI of the High-Level Expert Group on Artificial Intelligence (AI HLEG).

- **[3] Recital 26**

> In order to introduce a proportionate and effective set of binding rules for AI systems, a clearly defined risk-based approach should be followed. That approach should tailor the type and content of such rules to the intensity and scope of the risks that AI systems can generate. It is therefore necessary to prohibit certain unacceptable AI practices, to lay down requirements for high-risk AI systems and obligations for the relevant operators, and to lay down transparency obligations for certain AI systems.

**Provisions the golden set expects**

- **Recital 7**

> In order to ensure a consistent and high level of protection of public interests as regards health, safety and fundamental rights, common rules for high-risk AI systems should be established. Those rules should be consistent with the Charter, non-discriminatory and in line with the Union’s international trade commitments. They should also take into account the European Declaration on Digital Rights and Principles for the Digital Decade and the Ethics guidelines for trustworthy AI of the High-Level Expert Group on Artificial Intelligence (AI HLEG).

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [opus] Recital 7 states the goals and principles of the high-risk rules, and the answer adds Recital 26 (risk-based approach) accurately. Recital 26 is context, not needed, so Recital 7 alone is a right golden.

---

## 16. qa-0077 (en, recital)

<!-- id: qa-0077 -->

**Question:** Why is this regulation being implemented at the EU level instead of letting individual countries handle it?

**Answer:**

> The Regulation aims to establish a governance framework that coordinates and supports application at the national level while building capabilities and expertise at the Union level [1]. This framework is intended to integrate stakeholders and strengthen the functioning of the digital single market [1]. To ensure uniform conditions for the implementation of the Regulation, implementing powers should be conferred on the Commission [3]. Note that these points are based on recitals, which are not binding [1][3].

**Passages the answer cites**

- **[1] Recital 148**

> This Regulation should establish a governance framework that both allows to coordinate and support the application of this Regulation at national level, as well as build capabilities at Union level and integrate stakeholders in the field of AI.
> The effective implementation and enforcement of this Regulation require a governance framework that allows to coordinate and build up central expertise at Union level.
> The AI Office was established by Commission Decision and has as its mission to develop Union expertise and capabilities in the field of AI and to contribute to the implementation of Union law on AI.
> Member States should facilitate the tasks of the AI Office with a view to support the development of Union expertise and capabilities at Union level and to strengthen the functioning of the digital single market.
> Furthermore, a Board composed of representatives of the Member States, a scientific panel to integrate the scientific community and an advisory forum to contribute stakeholder input to the implementation of this Regulation, at Union and national level, should be established.
> The development of Union expertise and capabilities should also include making use of existing resources and expertise, in particular through synergies with structures built up in the context of the Union level enforcement of other law and synergies with related initiatives at Union level, such as the EuroHPC Joint Undertaking and the AI testing and experimentation facilities under the Digital Europe Programme.

- **[3] Recital 175**

> In order to ensure uniform conditions for the implementation of this Regulation, implementing powers should be conferred on the Commission. Those powers should be exercised in accordance with Regulation (EU) No 182/2011 of the European Parliament and of the Council .

**Provisions the golden set expects**

- **Recital 176**

> Since the objective of this Regulation, namely to improve the functioning of the internal market and to promote the uptake of human centric and trustworthy AI, while ensuring a high level of protection of health, safety, fundamental rights enshrined in the Charter, including democracy, the rule of law and environmental protection against harmful effects of AI systems in the Union and supporting innovation, cannot be sufficiently achieved by the Member States and can rather, by reason of the scale or effects of the action, be better achieved at Union level, the Union may adopt measures in accordance with the principle of subsidiarity as set out in Article 5 TEU. In accordance with the principle of proportionality as set out in that Article, this Regulation does not go beyond what is necessary in order to achieve that objective.

**Is the answer right?**

- [ ] correct and complete
- [ ] correct but incomplete
- [x] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [ ] yes
- [x] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [x] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [opus] The answer never gives the reason for EU-level action: subsidiarity in Recital 176, and fragmentation of the internal market from diverging national rules in Recital 3, which answers the question just as directly. Recital 148 ties strengthening the digital single market to Member States facilitating the AI Office, not to the governance framework as the answer states.

---

## 17. qa-0022 (en, multi_hop)

<!-- id: qa-0022 -->

**Question:** What do we need to do to ensure our high-risk AI system meets all necessary requirements and stays safe throughout its life?

**Answer:**

> To ensure a high-risk AI system meets requirements and remains safe, providers must implement a risk-management system that is a continuous, iterative process run throughout the entire lifecycle of the system [4]. This process should identify and mitigate risks to health, safety, and fundamental rights, including risks from foreseeable misuse or interactions with the environment [4]. Technical robustness is also required, meaning systems should be resilient against errors or unexpected situations through measures like fail-safe plans [2]. Additionally, providers must maintain technical documentation and keep records, such as automatic logs of events, to enable traceability and monitoring throughout the system's lifetime [1]. Note that some of these descriptions are based on recitals, which are not binding [1][2][4].

**Passages the answer cites**

- **[1] Recital 71**

> Having comprehensible information on how high-risk AI systems have been developed and how they perform throughout their lifetime is essential to enable traceability of those systems, verify compliance with the requirements under this Regulation, as well as monitoring of their operations and post market monitoring. This requires keeping records and the availability of technical documentation, containing information which is necessary to assess the compliance of the AI system with the relevant requirements and facilitate post market monitoring. Such information should include the general characteristics, capabilities and limitations of the system, algorithms, data, training, testing and validation processes used as well as documentation on the relevant risk-management system and drawn in a clear and comprehensive form. The technical documentation should be kept up to date, appropriately throughout the lifetime of the AI system. Furthermore, high-risk AI systems should technically allow for the automatic recording of events, by means of logs, over the duration of the lifetime of the system.

- **[2] Recital 75**

> Technical robustness is a key requirement for high-risk AI systems. They should be resilient in relation to harmful or otherwise undesirable behaviour that may result from limitations within the systems or the environment in which the systems operate (e.g. errors, faults, inconsistencies, unexpected situations). Therefore, technical and organisational measures should be taken to ensure robustness of high-risk AI systems, for example by designing and developing appropriate technical solutions to prevent or minimise harmful or otherwise undesirable behaviour. Those technical solution may include for instance mechanisms enabling the system to safely interrupt its operation (fail-safe plans) in the presence of certain anomalies or when operation takes place outside certain predetermined boundaries. Failure to protect against these risks could lead to safety impacts or negatively affect the fundamental rights, for example due to erroneous decisions or wrong or biased outputs generated by the AI system.

- **[4] Recital 65**

> The risk-management system should consist of a continuous, iterative process that is planned and run throughout the entire lifecycle of a high-risk AI system.
> That process should be aimed at identifying and mitigating the relevant risks of AI systems on health, safety and fundamental rights.
> The risk-management system should be regularly reviewed and updated to ensure its continuing effectiveness, as well as justification and documentation of any significant decisions and actions taken subject to this Regulation.
> This process should ensure that the provider identifies risks or adverse impacts and implements mitigation measures for the known and reasonably foreseeable risks of AI systems to the health, safety and fundamental rights in light of their intended purpose and reasonably foreseeable misuse, including the possible risks arising from the interaction between the AI system and the environment within which it operates.
> The risk-management system should adopt the most appropriate risk-management measures in light of the state of the art in AI.
> When identifying the most appropriate risk-management measures, the provider should document and explain the choices made and, when relevant, involve experts and external stakeholders.
> In identifying the reasonably foreseeable misuse of high-risk AI systems, the provider should cover uses of AI systems which, while not directly covered by the intended purpose and provided for in the instruction for use may nevertheless be reasonably expected to result from readily predictable human behaviour in the context of the specific characteristics and use of a particular AI system.
> Any known or foreseeable circumstances related to the use of the high-risk AI system in accordance with its intended purpose or under conditions of reasonably foreseeable misuse, which may lead to risks to the health and safety or fundamental rights should be included in the instructions for use that are provided by the provider.
> This is to ensure that the deployer is aware and takes them into account when using the high-risk AI system.
> Identifying and implementing risk mitigation measures for foreseeable misuse under this Regulation should not require specific additional training for the high-risk AI system by the provider to address foreseeable misuse.
> The providers however are encouraged to consider such additional training measures to mitigate reasonable foreseeable misuses as necessary and appropriate.

**Provisions the golden set expects**

- **Art. 8(1)**

> High-risk AI systems shall comply with the requirements laid down in this Section, taking into account their intended purpose as well as the generally acknowledged state of the art on AI and AI-related technologies. The risk management system referred to in Article 9 shall be taken into account when ensuring compliance with those requirements.

- **Art. 9**

> A risk management system shall be established, implemented, documented and maintained in relation to high-risk AI systems.
> For providers of high-risk AI systems that are subject to requirements regarding internal risk management processes under other relevant provisions of Union law, the aspects provided in paragraphs 1 to 9 may be part of, or combined with, the risk management procedures established pursuant to that law.
> The risk management system shall be understood as a continuous iterative process planned and run throughout the entire lifecycle of a high-risk AI system, requiring regular systematic review and updating. It shall comprise the following steps:
> (a) the identification and analysis of the known and the reasonably foreseeable risks that the high-risk AI system can pose to health, safety or fundamental rights when the high-risk AI system is used in accordance with its intended purpose;
> (b) the estimation and evaluation of the risks that may emerge when the high-risk AI system is used in accordance with its intended purpose, and under conditions of reasonably foreseeable misuse;
> (c) the evaluation of other risks possibly arising, based on the analysis of data gathered from the post-market monitoring system referred to in Article 72;
> (d) the adoption of appropriate and targeted risk management measures designed to address the risks identified pursuant to point (a).
> The risks referred to in this Article shall concern only those which may be reasonably mitigated or eliminated through the development or design of the high-risk AI system, or the provision of adequate technical information.
> The risk management measures referred to in paragraph 2, point (d), shall give due consideration to the effects and possible interaction resulting from the combined application of the requirements set out in this Section, with a view to minimising risks more effectively while achieving an appropriate balance in implementing the measures to fulfil those requirements.
> The risk management measures referred to in paragraph 2, point (d), shall be such that the relevant residual risk associated with each hazard, as well as the overall residual risk of the high-risk AI systems is judged to be acceptable.
> In identifying the most appropriate risk management measures, the following shall be ensured:
> (a) elimination or reduction of risks identified and evaluated pursuant to paragraph 2 in as far as technically feasible through adequate design and development of the high-risk AI system;
> (b) where appropriate, implementation of adequate mitigation and control measures addressing risks that cannot be eliminated;
> (c) provision of information required pursuant to Article 13 and, where appropriate, training to deployers.
> With a view to eliminating or reducing risks related to the use of the high-risk AI system, due consideration shall be given to the technical knowledge, experience, education, the training to be expected by the deployer, and the presumable context in which the system is intended to be used.
> High-risk AI systems shall be tested for the purpose of identifying the most appropriate and targeted risk management measures. Testing shall ensure that high-risk AI systems perform consistently for their intended purpose and that they are in compliance with the requirements set out in this Section.
> Testing procedures may include testing in real-world conditions in accordance with Article 60.
> The testing of high-risk AI systems shall be performed, as appropriate, at any time throughout the development process, and, in any event, prior to their being placed on the market or put into service. Testing shall be carried out against prior defined metrics and probabilistic thresholds that are appropriate to the intended purpose of the high-risk AI system.
> When implementing the risk management system as provided for in paragraphs 1 to 7, providers shall give consideration to whether in view of its intended purpose the high-risk AI system is likely to have [...]

**Is the answer right?**

- [ ] correct and complete
- [x] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [x] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Statements are supported by Recitals 65, 71 and 75 but rest only on non-binding recitals. They omit the operative obligations: Art. 8 and 9 compliance and risk management, the Section 2 requirements, Art. 16 and 17 provider duties, Art. 43 conformity assessment and Art. 72 post-market monitoring. The question is very broad, so the golden set is also partial.

---

## 18. qa-0071 (en, factual)

<!-- id: qa-0071 -->

**Question:** How is conformity determined if we undergo an evaluation of our technical documentation and quality management system?

**Answer:**

> For high-risk AI systems listed in Annex III, point 1, providers may choose a procedure involving a notified body to assess both the quality management system and the technical documentation [4]. A notified body assesses the quality management system to see if it meets specific requirements and notifies the provider of its decision [2]. The provider must also lodge an application with a notified body of their choice to assess the technical documentation [7]. During this examination, the notified body may require more evidence, perform its own tests, or, if necessary after other means fail, access the AI system's training and trained models [3][7]. If the AI system complies with the required standards, the notified body issues a Union technical documentation assessment certificate [3].

**Passages the answer cites**

- **[2] Annex VII, point 3**

> 3.1. The application of the provider shall include:
> 3.2. The quality management system shall be assessed by the notified body, which shall determine whether it satisfies the requirements referred to in Article 17.
> The decision shall be notified to the provider or its authorised representative.
> The notification shall contain the conclusions of the assessment of the quality management system and the reasoned assessment decision.
> 3.3. The quality management system as approved shall continue to be implemented and maintained by the provider so that it remains adequate and efficient.
> 3.4. Any intended change to the approved quality management system or the list of AI systems covered by the latter shall be brought to the attention of the notified body by the provider.
> The proposed changes shall be examined by the notified body, which shall decide whether the modified quality management system continues to satisfy the requirements referred to in point 3.2 or whether a reassessment is necessary.
> The notified body shall notify the provider of its decision. The notification shall contain the conclusions of the examination of the changes and the reasoned assessment decision.
> the name and address of the provider and, if the application is lodged by an authorised representative, also their name and address;
> the list of AI systems covered under the same quality management system;
> the technical documentation for each AI system covered under the same quality management system;
> the documentation concerning the quality management system which shall cover all the aspects listed under Article 17;
> a description of the procedures in place to ensure that the quality management system remains adequate and effective;
> a written declaration that the same application has not been lodged with any other notified body.

- **[3] Annex VII, point 4**

> 4.1. In addition to the application referred to in point 3, an application with a notified body of their choice shall be lodged by the provider for the assessment of the technical documentation relating to the AI system which the provider intends to place on the market or put into service and which is covered by the quality management system referred to under point 3.
> 4.2. The application shall include:
> 4.3. The technical documentation shall be examined by the notified body. Where relevant, and limited to what is necessary to fulfil its tasks, the notified body shall be granted full access to the training, validation, and testing data sets used, including, where appropriate and subject to security safeguards, through API or other relevant technical means and tools enabling remote access.
> 4.4. In examining the technical documentation, the notified body may require that the provider supply further evidence or carry out further tests so as to enable a proper assessment of the conformity of the AI system with the requirements set out in Chapter III, Section 2. Where the notified body is not satisfied with the tests carried out by the provider, the notified body shall itself directly carry out adequate tests, as appropriate.
> 4.5. Where necessary to assess the conformity of the high-risk AI system with the requirements set out in Chapter III, Section 2, after all other reasonable means to verify conformity have been exhausted and have proven to be insufficient, and upon a reasoned request, the notified body shall also be granted access to the training and trained models of the AI system, including its relevant parameters. Such access shall be subject to existing Union law on the protection of intellectual property and trade secrets.
> 4.6. The decision of the notified body shall be notified to the provider or its authorised representative. The notification shall contain the conclusions of the assessment of the technical documentation and the reasoned assessment decision.
> Where the AI system is in conformity with the requirements set out in Chapter III, Section 2, the notified body shall issue a Union technical documentation assessment certificate. The certificate shall indicate the name and address of the provider, the conclusions of the examination, the conditions (if any) for its validity and the data necessary for the identification of the AI system.
> The certificate and its annexes shall contain all relevant information to allow the conformity of the AI system to be evaluated, and to allow for control of the AI system while in use, where applicable.
> Where the AI system is not in conformity with the requirements set out in Chapter III, Section 2, the notified body shall refuse to issue a Union technical documentation assessment certificate and shall inform the applicant accordingly, giving detailed reasons for its refusal.
> Where the AI system does not meet the requirement relating to the data used to train it, re-training of the AI system will be needed prior to the application for a new conformity assessment. In this case, the reasoned assessment decision of the notified body refusing to issue the Union technical documentation assessment certificate shall contain specific considerations on the quality data used to train the AI system, in particular on the reasons for non-compliance.
> 4.7. Any change to the AI system that could affect the compliance of the AI system with the requirements or its intended purpose shall be assessed by the notified body which issued the Union technical documentation assessment certificate. The provider shall inform such notified body of its intention to introduce any of the abovementioned changes, or if it otherwise becomes aware of the occurrence of such changes. The intended changes shall be assessed by the notified body, which shall decide whether those changes require a new conformity assessment in accordance with Article 43(4) or whether they could be addressed by means of a supplement to the Union  [...]

- **[4] Art. 43(1)(b)**

> the assessment of the quality management system and the assessment of the technical documentation, with the involvement of a notified body, referred to in Annex VII.

- **[7] Annex VII, point 4**

> 4.1. In addition to the application referred to in point 3, an application with a notified body of their choice shall be lodged by the provider for the assessment of the technical documentation relating to the AI system which the provider intends to place on the market or put into service and which is covered by the quality management system referred to under point 3.
> 4.2. The application shall include:
> 4.3. The technical documentation shall be examined by the notified body. Where relevant, and limited to what is necessary to fulfil its tasks, the notified body shall be granted full access to the training, validation, and testing data sets used, including, where appropriate and subject to security safeguards, through API or other relevant technical means and tools enabling remote access.
> 4.4. In examining the technical documentation, the notified body may require that the provider supply further evidence or carry out further tests so as to enable a proper assessment of the conformity of the AI system with the requirements set out in Chapter III, Section 2. Where the notified body is not satisfied with the tests carried out by the provider, the notified body shall itself directly carry out adequate tests, as appropriate.
> 4.5. Where necessary to assess the conformity of the high-risk AI system with the requirements set out in Chapter III, Section 2, after all other reasonable means to verify conformity have been exhausted and have proven to be insufficient, and upon a reasoned request, the notified body shall also be granted access to the training and trained models of the AI system, including its relevant parameters. Such access shall be subject to existing Union law on the protection of intellectual property and trade secrets.
> 4.6. The decision of the notified body shall be notified to the provider or its authorised representative. The notification shall contain the conclusions of the assessment of the technical documentation and the reasoned assessment decision.
> Where the AI system is in conformity with the requirements set out in Chapter III, Section 2, the notified body shall issue a Union technical documentation assessment certificate. The certificate shall indicate the name and address of the provider, the conclusions of the examination, the conditions (if any) for its validity and the data necessary for the identification of the AI system.
> The certificate and its annexes shall contain all relevant information to allow the conformity of the AI system to be evaluated, and to allow for control of the AI system while in use, where applicable.
> Where the AI system is not in conformity with the requirements set out in Chapter III, Section 2, the notified body shall refuse to issue a Union technical documentation assessment certificate and shall inform the applicant accordingly, giving detailed reasons for its refusal.
> Where the AI system does not meet the requirement relating to the data used to train it, re-training of the AI system will be needed prior to the application for a new conformity assessment. In this case, the reasoned assessment decision of the notified body refusing to issue the Union technical documentation assessment certificate shall contain specific considerations on the quality data used to train the AI system, in particular on the reasons for non-compliance.
> 4.7. Any change to the AI system that could affect the compliance of the AI system with the requirements or its intended purpose shall be assessed by the notified body which issued the Union technical documentation assessment certificate. The provider shall inform such notified body of its intention to introduce any of the abovementioned changes, or if it otherwise becomes aware of the occurrence of such changes. The intended changes shall be assessed by the notified body, which shall decide whether those changes require a new conformity assessment in accordance with Article 43(4) or whether they could be addressed by means of a supplement to the Union  [...]

**Provisions the golden set expects**

- **Annex VII, point 1**

> Conformity based on an assessment of the quality management system and an assessment of the technical documentation is the conformity assessment procedure based on points 2 to 5.

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [x] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [opus] The content follows Annex VII points 3-4 accurately. However, the restriction to Annex III point 1 and the provider's choice come from the Art. 43(1) chapeau, not from the cited Art. 43(1)(b) passage. Golden Annex VII point 1 is only an introductory line; the substance is in points 3-4 (and 5). [opus recheck, passages as the model saw them] The Art. 43(1)(b) passage as the model saw it carried the paragraph 1 lead-in ('For high-risk AI systems listed in point 1 of Annex III ... the provider shall opt for one of the following ...'), which backs both the Annex III point 1 restriction and the choice; the other statements match Annex VII points 3.2, 4.1 and 4.4-4.6.

---

## 19. qa-0138 (it, factual)

<!-- id: qa-0138 -->

**Question:** Cosa deve fare la nostra azienda se utilizziamo un sistema di intelligenza artificiale ad alto rischio e sospettiamo che possa causare dei pericoli?

**Answer:**

> Se utilizzate un sistema di IA ad alto rischio, i deployer svolgono un ruolo fondamentale nel garantire la tutela dei diritti fondamentali [4]. Poiché i deployer hanno una conoscenza più puntuale del contesto di utilizzo, possono individuare potenziali rischi significativi che potrebbero non essere stati previsti durante la fase di sviluppo [4]. È inoltre importante che i deployer informino le persone fisiche che sono soggette all'uso del sistema, includendo informazioni sulla finalità prevista e sul tipo di decisioni adottate [4].

**Passages the answer cites**

- **[4] Considerando 93**

> Se da un lato i rischi legati ai sistemi di IA possono risultare dal modo in cui tali sistemi sono progettati, dall'altro essi possono derivare anche dal modo in cui tali sistemi di IA sono utilizzati.
> I deployer di sistemi di IA ad alto rischio svolgono pertanto un ruolo fondamentale nel garantire la tutela dei diritti fondamentali, integrando gli obblighi del fornitore nello sviluppo del sistema di IA.
> I deployer sono nella posizione migliore per comprendere come il sistema di IA ad alto rischio sarà utilizzato concretamente e possono pertanto individuare potenziali rischi significativi non previsti nella fase di sviluppo, in ragione di una conoscenza più puntuale del contesto di utilizzo e delle persone o dei gruppi di persone che potrebbero essere interessati, compresi i gruppi vulnerabili.
> I deployer dei sistemi di IA ad alto rischio elencati in un allegato del presente regolamento svolgono inoltre un ruolo cruciale per informare le persone fisiche e, quando adottano decisioni o assistono nell'adozione di decisioni che riguardano persone fisiche, dovrebbero informare, se del caso, queste ultime che sono soggette all'uso del sistema di IA ad alto rischio.
> Tale informazione dovrebbe includere la finalità prevista e il tipo di decisioni adottate.
> Il deployer dovrebbe informare inoltre le persone fisiche del loro diritto a una spiegazione previsto dal presente regolamento.
> Per quanto riguarda i sistemi di IA ad alto rischio utilizzati a fini di attività di contrasto, tale obbligo dovrebbe essere attuato conformemente all'articolo 13 della direttiva (UE) 2016/680.

**Provisions the golden set expects**

- **Art. 26, par. 5**

> I deployer monitorano il funzionamento del sistema di IA ad alto rischio sulla base delle istruzioni per l'uso e, se del caso, informano i fornitori a tale riguardo conformemente all'articolo 72. Qualora abbiano motivo di ritenere che l'uso del sistema di IA ad alto rischio in conformità delle istruzioni possa comportare che il sistema di IA presenti un rischio ai sensi dell'articolo 79, paragrafo 1, i deployer ne informano, senza indebito ritardo, il fornitore o il distributore e la pertinente autorità di vigilanza del mercato e sospendono l'uso di tale sistema. Qualora abbiano individuato un incidente grave, i deployer ne informano immediatamente anche il fornitore, in primo luogo, e successivamente l'importatore o il distributore e le pertinenti autorità di vigilanza del mercato. Nel caso in cui il deployer non sia in grado di raggiungere il fornitore, si applica mutatis mutandis l'articolo 73. Tale obbligo non riguarda i dati operativi sensibili dei deployer dei sistemi di IA che sono autorità di contrasto.
> Per i deployer che sono istituti finanziari soggetti a requisiti in materia di governance, di dispositivi o di processi interni stabiliti a norma del diritto dell'Unione in materia di servizi finanziari, l'obbligo di monitoraggio di cui al primo comma si considera soddisfatto se sono soddisfatte le regole sui dispositivi, sui processi e sui meccanismi di governance interna a norma del pertinente diritto in materia di servizi finanziari.

**Is the answer right?**

- [ ] correct and complete
- [ ] correct but incomplete
- [x] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Art. 26(5) says what to do: inform the provider or distributor and the market surveillance authority without delay and suspend use, and report serious incidents (Art. 73). The answer relies on Recital 93 and only talks about informing affected people and the role of deployers, missing the point.

---

## 20. qa-0054 (en, factual)

<!-- id: qa-0054 -->

**Question:** If our high-risk AI system is already covered by other EU regulations that require a CE mark, how should we handle the marking?

**Answer:**

> If your high-risk AI system is subject to other Union laws that also require a CE marking, the marking must indicate that the system fulfills the requirements of that other law [2]. High-risk AI systems should bear the CE marking to show they comply with this Regulation so they can move freely within the internal market [1]. For high-risk AI systems, the marking must be affixed visibly, legibly, and indelibly [3]. If affixing it directly is not possible or warranted due to the nature of the system, it should be placed on the packaging or the accompanying documentation [3][8].

**Passages the answer cites**

- **[1] Recital 129**

> High-risk AI systems should bear the CE marking to indicate their conformity with this Regulation so that they can move freely within the internal market. For high-risk AI systems embedded in a product, a physical CE marking should be affixed, and may be complemented by a digital CE marking. For high-risk AI systems only provided digitally, a digital CE marking should be used. Member States should not create unjustified obstacles to the placing on the market or the putting into service of high-risk AI systems that comply with the requirements laid down in this Regulation and bear the CE marking.

- **[2] Art. 48(5)**

> Where high-risk AI systems are subject to other Union law which also provides for the affixing of the CE marking, the CE marking shall indicate that the high-risk AI system also fulfil the requirements of that other law.

- **[3] Art. 48(3)**

> The CE marking shall be affixed visibly, legibly and indelibly for high-risk AI systems. Where that is not possible or not warranted on account of the nature of the high-risk AI system, it shall be affixed to the packaging or to the accompanying documentation, as appropriate.

- **[8] Art. 16(h)**

> affix the CE marking to the high-risk AI system or, where that is not possible, on its packaging or its accompanying documentation, to indicate conformity with this Regulation, in accordance with Article 48;

**Provisions the golden set expects**

- **Art. 48(5)**

> Where high-risk AI systems are subject to other Union law which also provides for the affixing of the CE marking, the CE marking shall indicate that the high-risk AI system also fulfil the requirements of that other law.

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [opus] Art. 48(5) answers the question directly, and every other statement matches Art. 48(3), Art. 16(h) and Recital 129. Art. 48(3) is general affixing rules, not needed for the dual-legislation case.

---

## 21. qa-0181 (en, unanswerable)

<!-- id: qa-0181 -->

**Question:** How much should we budget for the specific fees charged by a notified body for a high-risk AI system conformity assessment?

**Answer:**

> The fees for testing and assessment activities are levied on the provider of a high-risk AI system who has applied for a third-party conformity assessment to the Commission [1]. The provider must pay the costs related to the services that the Commission entrusts to notified bodies directly to the notified body [1]. The provided passages do not specify the exact amount or a specific budget for these fees [NO_ANSWER].

**Passages the answer cites**

- **[1] Art. 75(1e)**

> The AI Office shall be responsible for conformity assessments and tests of AI systems referred to in paragraph 1 of this Article that are classified as high-risk and subject to a third-party conformity assessment pursuant to Article 43 before such AI systems are placed on the market or put into service. Those tests and assessments shall verify that the systems comply with the relevant requirements of this Regulation and may be placed on the market or put into service in the Union in accordance with this Regulation. The Commission shall entrust the performance of those tests or assessments to notified bodies designated in accordance with this Regulation, in which case the notified body shall act on behalf of the Commission. If a notified body to which the Commission has delegated tasks under this paragraph does not perform those tasks adequately, the Commission may withdraw the delegation with immediate effect.
> The fees for testing and assessment activities shall be levied on the provider of a high-risk AI system who has applied for a third-party conformity assessment to the Commission. The provider shall pay the costs related to the services entrusted by the Commission to the notified bodies in accordance with this Article directly to the notified body.

**Provisions the golden set expects**

None: the golden set marks this question as not answered by the texts.

**Is the answer right?**

- [ ] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [x] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [opus] No text sets fee amounts, so the golden 'not answered' is right and the answer cannot be 'correct'. It also presents the Art. 75(1e) fee rule, which only covers AI Office-supervised systems under Art. 75(1), as if it applied to any high-risk system; the statements themselves restate the passage faithfully.

---

## 22. qa-0182 (en, unanswerable)

<!-- id: qa-0182 -->

**Question:** Is there a specific list of approved industry bodies that are authorized to draft these codes of conduct?

**Answer:**

> No, there is no specific list of approved industry bodies. Codes of conduct may be drawn up by individual providers or deployers of AI systems, or by organisations representing them, or by both [4]. These processes may also involve the participation of interested stakeholders and their representative organisations, such as civil society organisations and academia [4]. Additionally, the AI Office may invite all providers of general-purpose AI models and relevant national competent authorities to participate in drawing up codes of practice [5].

**Passages the answer cites**

- **[4] Art. 95(3)**

> Codes of conduct may be drawn up by individual providers or deployers of AI systems or by organisations representing them or by both, including with the involvement of any interested stakeholders and their representative organisations, including civil society organisations and academia. Codes of conduct may cover one or more AI systems taking into account the similarity of the intended purpose of the relevant systems.

- **[5] Art. 56(3)**

> The AI Office may invite all providers of general-purpose AI models, as well as relevant national competent authorities, to participate in the drawing-up of codes of practice. Civil society organisations, industry, academia and other relevant stakeholders, such as downstream providers and independent experts, may support the process.

**Provisions the golden set expects**

None: the golden set marks this question as not answered by the texts.

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [ ] incomplete: other provisions answer it too
- [x] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [opus] Art. 95(3) says codes of conduct may be drawn up by any providers or deployers or organisations representing them, and Art. 95(1)-(2) only has the AI Office and Member States facilitate, so the texts do answer: there is no approval list. The opening 'No' is the direct conclusion of the [4] sentence that follows it, and the [5] statement faithfully reports Art. 56(3), which it labels as codes of practice.

---

## 23. qa-0057 (en, factual)

<!-- id: qa-0057 -->

**Question:** Does the AI Act cover software used to manage employees or track their performance at work?

**Answer:**

> Yes, AI systems used for employment, workers' management, and access to self-employment are classified as high-risk [2]. This includes systems intended to make decisions affecting the terms of work-related relationships, such as promotion or termination, or to allocate tasks based on individual behavior or traits [2]. Additionally, AI systems used to monitor and evaluate the performance and behavior of persons in such work-related relationships are also considered high-risk [2]. These systems are classified as high-risk because they may significantly impact workers' rights, livelihoods, and future career prospects [1] (note that Recital 1 is not binding).

**Passages the answer cites**

- **[1] Recital 57**

> AI systems used in employment, workers management and access to self-employment, in particular for the recruitment and selection of persons, for making decisions affecting terms of the work-related relationship, promotion and termination of work-related contractual relationships, for allocating tasks on the basis of individual behaviour, personal traits or characteristics and for monitoring or evaluation of persons in work-related contractual relationships, should also be classified as high-risk, since those systems may have an appreciable impact on future career prospects, livelihoods of those persons and workers’ rights. Relevant work-related contractual relationships should, in a meaningful manner, involve employees and persons providing services through platforms as referred to in the Commission Work Programme 2021. Throughout the recruitment process and in the evaluation, promotion, or retention of persons in work-related contractual relationships, such systems may perpetuate historical patterns of discrimination, for example against women, certain age groups, persons with disabilities, or persons of certain racial or ethnic origins or sexual orientation. AI systems used to monitor the performance and behaviour of such persons may also undermine their fundamental rights to data protection and privacy.

- **[2] Annex III, point 4**

> Employment, workers’ management and access to self-employment:
> (a) AI systems intended to be used for the recruitment or selection of natural persons, in particular to place targeted job advertisements, to analyse and filter job applications, and to evaluate candidates;
> (b) AI systems intended to be used to make decisions affecting terms of work-related relationships, the promotion or termination of work-related contractual relationships, to allocate tasks based on individual behaviour or personal traits or characteristics or to monitor and evaluate the performance and behaviour of persons in such relationships.

**Provisions the golden set expects**

- **Annex III, point 4(b)**

> (from aia/anx_III/pt_4)
> Employment, workers’ management and access to self-employment:
> (a) AI systems intended to be used for the recruitment or selection of natural persons, in particular to place targeted job advertisements, to analyse and filter job applications, and to evaluate candidates;
> (b) AI systems intended to be used to make decisions affecting terms of work-related relationships, the promotion or termination of work-related contractual relationships, to allocate tasks based on individual behaviour or personal traits or characteristics or to monitor and evaluate the performance and behaviour of persons in such relationships.

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [opus] Annex III point 4(b) covers task allocation and the monitoring or evaluation of workers' performance and behaviour, and Recital 57 gives the impact rationale. Calling [1] 'Recital 1' is a labelling slip in a framing aside, not an unsupported legal claim; the Art. 6(3) caveat is nuance the question does not require.

---

## 24. qa-0027 (en, factual)

<!-- id: qa-0027 -->

**Question:** What is my responsibility if the authorities take action regarding the high-risk AI system we are using?

**Answer:**

> If you are a deployer of a high-risk AI system, you must cooperate with the relevant competent authorities in any action they take regarding that system to implement this Regulation [3].

**Passages the answer cites**

- **[3] Art. 26(12)**

> Deployers shall cooperate with the relevant competent authorities in any action those authorities take in relation to the high-risk AI system in order to implement this Regulation.

**Provisions the golden set expects**

- **Art. 26(12)**

> Deployers shall cooperate with the relevant competent authorities in any action those authorities take in relation to the high-risk AI system in order to implement this Regulation.

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Art. 26(12) states exactly that deployers cooperate with competent authorities in any action on the high-risk system; the answer matches it.

---

## 25. qa-0172 (it, recital)

<!-- id: qa-0172 -->

**Question:** Come faranno le autorità a evitare che le diverse regole nazionali e di settore creino confusione per chi sviluppa intelligenza artificiale?

**Answer:**

> Per evitare che le normative nazionali e settoriali creino sovrapposizioni, interpretazioni incoerenti o applicazioni divergenti, la Commissione e le autorità competenti degli Stati membri devono garantire una supervisione coordinata [1]. È importante stabilire obblighi uniformi per gli operatori e garantire una tutela costante dei diritti e degli interessi pubblici in tutta l'Unione, evitando divergenze che ostacolino l'innovazione e la libera circolazione dei sistemi di IA [2]. Inoltre, l'ufficio per l'IA e le autorità nazionali dovrebbero coordinare le attività di esecuzione con altre autorità di vigilanza per rispettare i principi di leale cooperazione e proporzionalità [6]. Si precisa che queste indicazioni derivano da considerandi, i quali non sono disposizioni vincolanti [1][2][6].

**Passages the answer cites**

- **[1] Omnibus digitale sull'IA, considerando 4**

> Al fine di consentire l'innovazione in materia di IA nei settori pubblico e privato, è importante che la Commissione e le autorità competenti degli Stati membri garantiscano che la supervisione sulle normative settoriali e nazionali, la loro applicazione e il loro monitoraggio, non creino sovrapposizioni, interpretazioni incoerenti o applicazioni divergenti.

- **[2] Considerando 3**

> I sistemi di IA possono essere facilmente impiegati in un'ampia gamma di settori dell'economia e in molte parti della società, anche a livello transfrontaliero, e possono facilmente circolare in tutta l'Unione.
> Alcuni Stati membri hanno già preso in esame l'adozione di regole nazionali per garantire che l'IA sia affidabile e sicura e sia sviluppata e utilizzata nel rispetto degli obblighi in materia di diritti fondamentali.
> Normative nazionali divergenti possono determinare una frammentazione del mercato interno e diminuire la certezza del diritto per gli operatori che sviluppano, importano o utilizzano sistemi di IA.
> È pertanto opportuno garantire un livello di protezione costante ed elevato in tutta l'Unione al fine di conseguire un'IA affidabile, mentre dovrebbero essere evitate le divergenze che ostacolano la libera circolazione, l'innovazione, la diffusione e l'adozione dei sistemi di IA e dei relativi prodotti e servizi nel mercato interno, stabilendo obblighi uniformi per gli operatori e garantendo la tutela uniforme dei motivi imperativi di interesse pubblico e dei diritti delle persone in tutto il mercato interno, sulla base dell'articolo 114 del trattato sul funzionamento dell'Unione europea (TFUE).
> Nella misura in cui il presente regolamento prevede regole specifiche sulla protezione delle persone fisiche con riguardo al trattamento dei dati personali, consistenti in limitazioni dell'uso dei sistemi di IA per l'identificazione biometrica remota a fini di attività di contrasto, dell'uso dei sistemi di IA per le valutazione dei rischi delle persone fisiche a fini di attività di contrasto e dell'uso dei sistemi di IA di categorizzazione biometrica a fini di attività di contrasto, è opportuno basare il presente regolamento, per quanto riguarda tali regole specifiche, sull'articolo 16 TFUE.
> Alla luce di tali regole specifiche e del ricorso all'articolo 16 TFUE, è opportuno consultare il comitato europeo per la protezione dei dati.

- **[6] Omnibus digitale sull'IA, considerando 32**

> Inoltre, tenuto conto dell'attuale sistema di vigilanza e di esecuzione a norma del regolamento (UE) 2022/2065 del Parlamento europeo e del Consiglio , è opportuno conferire alla Commissione i poteri di un'autorità di vigilanza del mercato competente a norma del regolamento (UE) 2024/1689 quando un sistema di IA può essere considerato una piattaforma online di dimensioni molto grandi o un motore di ricerca online di dimensioni molto grandi in conformità del regolamento (UE) 2022/2065, o quando è integrato in una siffatta piattaforma o in un siffatto motore di ricerca.
> Ciò dovrebbe contribuire a garantire un esercizio coerente ed efficace dei poteri di controllo ed esecuzione della Commissione ai sensi del regolamento (UE) 2024/1689 e del regolamento (UE) 2022/2065, così come quelli applicabili ai modelli di IA per finalità generali integrati in tali piattaforme o motori di ricerca.
> Ciò è opportuno anche alla luce dell'importanza di tali piattaforme e motori di ricerca, in considerazione della loro portata, del loro impatto e dei danni complessi e considerevoli che potrebbero causare alla società.
> L'ambito di applicazione soggettivo di tale competenza esclusiva dovrebbe estendersi ai fornitori di tali sistemi di IA e ai loro deployer all'interno della stessa impresa.
> Nel caso di sistemi di IA integrati in piattaforme o motori di ricerca online di grandi dimensioni o che possono essere considerati tali, il punto di partenza per la valutazione dei sistemi di IA è costituito dalla valutazione dei rischi, dalle misure di attenuazione e dagli obblighi di revisione previsti dagli articoli 34, 35 e 37 del regolamento (UE) 2022/2065, fatti salvi i poteri dell'ufficio per l'IA di indagare e contestare ex post il mancato rispetto delle norme del regolamento (UE) 2024/1689.
> Nel contesto dell'analisi di tale valutazione dei rischi, delle misure di attenuazione e delle revisioni, i servizi della Commissione responsabili dell'applicazione del regolamento (UE) 2022/2065 possono chiedere il parere dell'ufficio per l'IA in merito all'esito di un'eventuale valutazione dei rischi precedente o parallela effettuata in conformità del regolamento (UE) 2024/1689 e all'applicabilità dei divieti a norma del regolamento (UE) 2024/1689.
> Inoltre l'ufficio per l'IA e le autorità nazionali competenti dovrebbero, in conformità del regolamento (UE) 2024/1689, coordinare le loro attività di esecuzione con le autorità competenti di vigilanza e di applicazione del regolamento (UE) 2022/2065, compresa la Commissione, al fine di garantire il rispetto dei principi di leale cooperazione, proporzionalità e ne bis in idem, mentre le informazioni ottenute a norma di un regolamento saranno utilizzate ai fini della vigilanza e dell'applicazione dell'altro solo previo consenso dell'impresa.
> In particolare tali autorità dovrebbero scambiarsi regolarmente opinioni e tenere conto, nei rispettivi ambiti di competenza, delle sanzioni pecuniarie e delle sanzioni inflitte allo stesso fornitore per la stessa condotta mediante una decisione definitiva in procedimenti relativi a violazioni di altre norme dell'Unione o nazionali, al fine di garantire che le sanzioni pecuniarie e le sanzioni complessivamente inflitte siano proporzionate e corrispondano alla gravità delle violazioni commesse.

**Provisions the golden set expects**

- **Omnibus digitale sull'IA, considerando 4**

> Al fine di consentire l'innovazione in materia di IA nei settori pubblico e privato, è importante che la Commissione e le autorità competenti degli Stati membri garantiscano che la supervisione sulle normative settoriali e nazionali, la loro applicazione e il loro monitoraggio, non creino sovrapposizioni, interpretazioni incoerenti o applicazioni divergenti.

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [ ] yes
- [x] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [opus] Omnibus Recital 4 is the direct answer and Recital 3 supports the second statement. The [6] statement generalises Omnibus Recital 32, which is limited to coordination with the authorities enforcing Regulation (EU) 2022/2065 (DSA), into coordination with 'other supervisory authorities', so it is a scope change.

---

## 26. qa-0041 (en, multi_hop)

<!-- id: qa-0041 -->

**Question:** As a small company or start-up, can we use a simplified version of the required quality management system for our high-risk AI systems?

**Answer:**

> Yes, SMEs, including start-ups, may comply with certain elements of the required quality management system in a simplified manner [1]. This is possible provided that the company does not have partner or linked enterprises [1]. The implementation of these aspects must remain proportionate to the size of the organization [5]. However, providers must always respect the necessary level of protection and rigour required to ensure their high-risk AI systems comply with the Regulation [1][5]. The Commission is responsible for developing guidelines on which elements may be simplified to meet the needs of SMEs [1].

**Passages the answer cites**

- **[1] Art. 63(1)**

> SMEs, including start-ups, may comply with certain elements of the quality management system required by Article 17 in a simplified manner, provided that they do not have partner enterprises or linked enterprises within the meaning of Recommendation 2003/361/EC. For that purpose, the Commission shall develop guidelines on the elements of the quality management system which may be complied with in a simplified manner considering the needs of SMEs, without affecting the level of protection or the need for compliance with the requirements in respect of high-risk AI systems.

- **[5] Art. 17(2)**

> The implementation of the aspects referred to in paragraph 1 shall be proportionate to the size of the provider’s organisation, in particular, if the provider is an SME, including a start-up, or an SMC. Providers shall, in any event, respect the degree of rigour and the level of protection required to ensure the compliance of their high-risk AI systems with this Regulation.

**Provisions the golden set expects**

- **Art. 63(1)**

> SMEs, including start-ups, may comply with certain elements of the quality management system required by Article 17 in a simplified manner, provided that they do not have partner enterprises or linked enterprises within the meaning of Recommendation 2003/361/EC. For that purpose, the Commission shall develop guidelines on the elements of the quality management system which may be complied with in a simplified manner considering the needs of SMEs, without affecting the level of protection or the need for compliance with the requirements in respect of high-risk AI systems.

- **Art. 17**

> a strategy for regulatory compliance, including compliance with conformity assessment procedures and procedures for the management of modifications to the high-risk AI system;
> techniques, procedures and systematic actions to be used for the design, design control and design verification of the high-risk AI system;
> techniques, procedures and systematic actions to be used for the development, quality control and quality assurance of the high-risk AI system;
> examination, test and validation procedures to be carried out before, during and after the development of the high-risk AI system, and the frequency with which they have to be carried out;
> technical specifications, including standards, to be applied and, where the relevant harmonised standards are not applied in full or do not cover all of the relevant requirements set out in Section 2, the means to be used to ensure that the high-risk AI system complies with those requirements;
> systems and procedures for data management, including data acquisition, data collection, data analysis, data labelling, data storage, data filtration, data mining, data aggregation, data retention and any other operation regarding the data that is performed before and for the purpose of the placing on the market or the putting into service of high-risk AI systems;
> the risk management system referred to in Article 9;
> the setting-up, implementation and maintenance of a post-market monitoring system, in accordance with Article 72;
> procedures related to the reporting of a serious incident in accordance with Article 73;
> the handling of communication with national competent authorities, other relevant authorities, including those providing or supporting the access to data, notified bodies, other operators, customers or other interested parties;
> systems and procedures for record-keeping of all relevant documentation and information;
> resource management, including security-of-supply related measures;
> an accountability framework setting out the responsibilities of the management and other staff with regard to all the aspects listed in this paragraph.
> The implementation of the aspects referred to in paragraph 1 shall be proportionate to the size of the provider’s organisation, in particular, if the provider is an SME, including a start-up, or an SMC. Providers shall, in any event, respect the degree of rigour and the level of protection required to ensure the compliance of their high-risk AI systems with this Regulation.
> Providers of high-risk AI systems that are subject to obligations regarding quality management systems or an equivalent function under relevant sectoral Union law may include the aspects listed in paragraph 1 as part of the quality management systems pursuant to that law.
> For providers that are financial institutions subject to requirements regarding their internal governance, arrangements or processes under Union financial services law, the obligation to put in place a quality management system, with the exception of paragraph 1, points (g), (h) and (i) of this Article, shall be deemed to be fulfilled by complying with the rules on internal governance arrangements or processes pursuant to the relevant Union financial services law. To that end, any harmonised standards referred to in Article 40 shall be taken into account.

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Art. 63(1) allows SMEs and start-ups without partner/linked enterprises to simplify elements of the Art. 17 QMS, with Commission guidelines; Art. 17(2) proportionality and rigour are correctly reported.

---

## 27. qa-0150 (it, factual)

<!-- id: qa-0150 -->

**Question:** Quali informazioni devo includere nella documentazione per descrivere un modello di intelligenza artificiale a uso generale?

**Answer:**

> La documentazione tecnica per i fornitori di modelli di IA per finalità generali deve includere una descrizione generale che specifichi i compiti del modello, le politiche di utilizzo accettabili, la data di pubblicazione, i metodi di distribuzione, l'architettura, il numero di parametri, la licenza e la modalità e il formato degli input e degli output [1]. È inoltre necessaria una descrizione dettagliata degli elementi del modello e del relativo processo di sviluppo [3]. Per i fornitori a valle che integrano il modello, le informazioni devono includere i mezzi tecnici per l'integrazione, la dimensione massima degli input e degli output e i dati utilizzati per l'addestramento, la prova e la convalida [4]. Se il modello presenta un rischio sistemico, occorre aggiungere informazioni sulle strategie di valutazione, sulle misure di test contraddittorio (come il red teaming) e sull'architettura del sistema [8].

**Passages the answer cites**

- **[1] Allegato XI, Sezione 1, punto 1**

> Una descrizione generale del modello di IA per finalità generali comprendente:
> a) i compiti che il modello è destinato a eseguire e il tipo e la natura dei sistemi di IA in cui può essere integrato;
> b) le politiche di utilizzo accettabili applicabili;
> c) la data di pubblicazione e i metodi di distribuzione;
> d) l'architettura e il numero di parametri;
> e) la modalità (ad esempio testo, immagine) e il formato degli input e degli output;
> f) la licenza.

- **[3] Allegato XI, Sezione 1, punto 2**

> Una descrizione dettagliata degli elementi del modello di cui al punto 1 e informazioni pertinenti sul processo di sviluppo, compresi gli elementi seguenti:
> Per quanto riguarda la lettera e), se il consumo energetico del modello non è noto, il consumo energetico può basarsi su informazioni relative alle risorse computazionali utilizzate.
> i mezzi tecnici (ad esempio istruzioni per l'uso, infrastruttura, strumenti) necessari per integrare il modello di IA per finalità generali nei sistemi di IA;
> le specifiche di progettazione del modello e del processo di addestramento, comprese le metodologie e le tecniche di addestramento, le principali scelte progettuali, comprese le motivazioni e le ipotesi formulate; gli aspetti che il modello è progettato per ottimizzare e la pertinenza dei diversi parametri, se del caso;
> informazioni sui dati utilizzati per l'addestramento, la prova e la convalida, se del caso, compresi il tipo e la provenienza dei dati e le metodologie di organizzazione (ad esempio pulizia, filtraggio, ecc.), il numero di punti di dati, la loro portata e le principali caratteristiche; il modo in cui i dati sono stati ottenuti e selezionati e tutte le altre misure per rilevare l'inadeguatezza delle fonti di dati e i metodi per rilevare distorsioni identificabili, se del caso;
> le risorse computazionali utilizzate per addestrare il modello (ad esempio il numero di operazioni in virgola mobile), il tempo di addestramento e altri dettagli pertinenti relativi all'addestramento;
> il consumo energetico noto o stimato del modello.

- **[4] Allegato XII, punto 2**

> Una descrizione degli elementi del modello e del processo relativo al suo sviluppo, compresi:
> a) i mezzi tecnici (ad esempio istruzioni per l'uso, infrastruttura, strumenti) necessari per integrare il modello di IA per finalità generali nei sistemi di IA;
> b) la modalità (ad esempio testo, immagine, ecc.) e il formato degli input e degli output e la loro dimensione massima (ad esempio, lunghezza della finestra contestuale, ecc.);
> c) informazioni sui dati utilizzati per l'addestramento, la prova e la convalida, se del caso, compresi il tipo e la provenienza dei dati e le metodologie di organizzazione.

- **[8] Allegato XI, Sezione 2**

> Informazioni aggiuntive che devono fornire i fornitori di modelli di IA per finalità generali con rischio sistemico
> 1. Una descrizione dettagliata delle strategie di valutazione, compresi i risultati della valutazione, sulla base dei protocolli e degli strumenti di valutazione pubblici disponibili o di altri metodi di valutazione. Le strategie di valutazione comprendono criteri di valutazione, metriche e metodi per l'individuazione delle limitazioni.
> 2. Se del caso, una descrizione dettagliata delle misure messe in atto al fine di effettuare il test contraddittorio (adversarial testing) interno e/o esterno (ad esempio, red teaming), adeguamenti dei modelli, compresi l'allineamento e la messa a punto.
> 3. Se del caso, una descrizione dettagliata dell'architettura del sistema che spiega in che modo i componenti software si basano l'uno sull'altro o si alimentano reciprocamente e si integrano nel processo complessivo.

**Provisions the golden set expects**

- **Allegato XII, punto 1**

> Una descrizione generale del modello di IA per finalità generali comprendente:
> a) i compiti che il modello è destinato a eseguire e il tipo e la natura dei sistemi di IA in cui può essere integrato;
> b) le politiche di utilizzo accettabili applicabili;
> c) la data di pubblicazione e i metodi di distribuzione;
> d) il modo in cui il modello interagisce o può essere utilizzato per interagire con hardware o software che non fanno parte del modello stesso, ove applicabile;
> e) le versioni del software pertinente relative all'uso del modello di IA per finalità generali, se del caso;
> f) l'architettura e il numero di parametri;
> g) la modalità (ad esempio testo, immagine) e il formato degli input e degli output;
> h) la licenza per il modello.

**Is the answer right?**

- [ ] correct and complete
- [x] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [x] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] The answer mixes Annex XI (authorities) and Annex XII (downstream providers) correctly, but omits Annex XII point 1(d)-(e) (interaction with hardware/software, software versions) and the detail of Annex XI Section 1 point 2 (training compute, energy consumption, design choices). The golden Annex XII point 1 is one valid answer, but Annex XI Section 1 also answers.

---

## 28. qa-0170 (it, recital)

<!-- id: qa-0170 -->

**Question:** Cosa posso fare se ritengo che l'uso di un sistema di intelligenza artificiale abbia violato le norme previste dal regolamento?

**Answer:**

> Se si sospetta che un fornitore o un deployer abbia violato il regolamento, un'autorità di vigilanza del mercato può chiedere all'ufficio per l'IA di valutare la questione per adottare le misure di controllo necessarie [1][2]. L'ufficio per l'IA può decidere di avviare un'indagine su tale non conformità e deve notificare l'avvio dell'indagine all'operatore del sistema di IA interessato [2]. Inoltre, l'ufficio per l'IA può esercitare i suoi poteri anche a seguito di un reclamo ricevuto [2].

**Passages the answer cites**

- **[1] Art. 75, par. 2a, lett. b)**

> una descrizione dei fatti pertinenti, le disposizioni del presente regolamento asseritamente violate ed eventuali motivi fondati e sufficienti per sospettare una violazione, compresa, se del caso, la descrizione degli effetti negativi della presunta violazione;

- **[2] Art. 75a, par. 2**

> Qualora abbia motivi ragionevoli per sospettare la non conformità al presente regolamento da parte di un fornitore o di un deployer di un sistema di IA di cui all'articolo 75, paragrafo 1, del presente regolamento l'ufficio per l'IA può adottare una decisione di avviare un'indagine su tale non conformità conformemente all'articolo 14, paragrafo 4, lettera f), del regolamento (UE) 2019/1020. L'ufficio per l'IA notifica all'operatore del sistema di IA interessato l'avvio di tale indagine. L'ufficio per l'IA può esercitare i poteri di cui al paragrafo 1 del presente articolo di propria iniziativa o a seguito di un reclamo ricevuto a norma dell'articolo 85 del presente regolamento, anche prima di avviare un'indagine a norma dell'articolo 14, paragrafo 4, lettera f), del regolamento (UE) 2019/1020.
> Qualora abbia motivo di sospettare la non conformità al presente regolamento da parte di un fornitore o di un deployer di un sistema di IA di cui all'articolo 75, paragrafo 1, l'autorità di vigilanza del mercato può inviare all'ufficio per l'IA una richiesta affinché valuti la questione.

**Provisions the golden set expects**

- **Considerando 170**

> Il diritto dell'Unione e nazionale prevedono già mezzi di ricorso efficaci per le persone fisiche e giuridiche sui cui diritti e sulle cui libertà incide negativamente l'uso dei sistemi di IA. Fatti salvi tali mezzi di ricorso, qualsiasi persona fisica o giuridica che abbia motivo di ritenere che vi sia stata una violazione del presente regolamento dovrebbe avere il diritto di presentare un reclamo alla pertinente autorità di vigilanza del mercato.

**Is the answer right?**

- [ ] correct and complete
- [ ] correct but incomplete
- [x] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [ ] yes
- [x] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [x] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [opus] Art. 85 (operative) and Recital 170 give any person the right to complain to the market surveillance authority; the answer instead describes authority-to-AI-Office referrals (Art. 75(2a), Art. 75a(2)) and misses the point. 'In order to take the necessary supervisory and enforcement measures' is only in the uncited Art. 75(2a) lead-in, not in [1] or [2].

---

## 29. qa-0155 (it, factual)

<!-- id: qa-0155 -->

**Question:** Quali informazioni devo documentare riguardo al processo di creazione del mio sistema di intelligenza artificiale?

**Answer:**

> Per documentare il processo di sviluppo del sistema di IA, è necessario fornire una descrizione dettagliata degli elementi del sistema e delle specifiche di progettazione, inclusa la logica generale e degli algoritmi [3]. Occorre inoltre indicare le principali scelte di progettazione, le motivazioni e le ipotesi formulate, specialmente riguardo ai gruppi di persone destinatari del sistema [3]. Devono essere incluse le procedure di convalida e di prova utilizzate, con informazioni sui dati impiegati e sulle metriche per misurare accuratezza, robustezza e impatti discriminatori [2]. Infine, è necessario documentare eventuali modifiche predeterminate del sistema e le relative soluzioni tecniche per garantirne la conformità [4].

**Passages the answer cites**

- **[2] Allegato IV, punto 2, lett. g)**

> le procedure di convalida e di prova utilizzate, comprese le informazioni sui dati di convalida e di prova utilizzati e sulle loro principali caratteristiche; le metriche utilizzate per misurare l'accuratezza, la robustezza e la conformità ad altri requisiti pertinenti di cui al capo III, sezione 2, nonché gli impatti potenzialmente discriminatori; i log delle prove e tutte le relazioni di prova corredate di data e firma delle persone responsabili, anche per quanto riguarda le modifiche predeterminate di cui alla lettera f);

- **[3] Allegato IV, punto 2, lett. b)**

> le specifiche di progettazione del sistema, vale a dire la logica generale del sistema di IA e degli algoritmi; le principali scelte di progettazione, comprese le motivazioni e le ipotesi formulate, anche per quanto riguarda le persone o i gruppi di persone sui quali il sistema è destinato a essere utilizzato; le principali scelte di classificazione; gli aspetti che il sistema è progettato per ottimizzare e la pertinenza dei diversi parametri; la descrizione dell'output atteso e della qualità dell'output del sistema; le decisioni in merito a eventuali compromessi posti in essere con riguardo alle soluzioni tecniche adottate per soddisfare i requisiti di cui al capo III, sezione 2;

- **[4] Allegato IV, punto 2, lett. f)**

> ove applicabile, una descrizione dettagliata delle modifiche predeterminate del sistema di IA e delle sue prestazioni, unitamente a tutte le informazioni pertinenti relative alle soluzioni tecniche adottate per garantire la conformità costante del sistema di IA ai requisiti pertinenti di cui al capo III, sezione 2;

**Provisions the golden set expects**

- **Allegato IV, punto 2, lett. a)**

> i metodi applicati e le azioni eseguite per lo sviluppo del sistema di IA, compresi, ove opportuno, il ricorso a sistemi o strumenti preaddestrati forniti da terzi e il modo in cui sono stati utilizzati, integrati o modificati dal fornitore;

**Is the answer right?**

- [ ] correct and complete
- [x] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [x] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] The answer cites only Annex IV point 2(b), (f), (g) and omits 2(a) methods and pre-trained tools, 2(c) architecture and compute, 2(d) data requirements, 2(e) human oversight, 2(h) cybersecurity. It also does not say Annex IV applies only to high-risk systems. The golden label lists only 2(a), but the whole of point 2 answers the question.

---

## 30. qa-0078 (en, recital)

<!-- id: qa-0078 -->

**Question:** What are the requirements for law enforcement to use real-time biometric identification in public areas?

**Answer:**

> To use real-time remote biometric identification systems in publicly accessible spaces for law enforcement, the use must be strictly necessary for specific objectives, such as searching for victims, preventing imminent threats, or locating suspects of serious crimes [8]. The use must be authorized in advance by a binding decision from a judicial or independent administrative authority of the Member State [4]. Before use, the law enforcement authority must complete a fundamental rights impact assessment and register the system in the EU database [1]. In duly justified cases of urgency, use may begin without prior authorization or registration, but authorization must be requested without undue delay and at the latest within 24 hours [1][4]. If such an authorization is later rejected, the use must stop immediately and all related data and results must be deleted [4].

**Passages the answer cites**

- **[1] Art. 5(2)**

> The use of ‘real-time’ remote biometric identification systems in publicly accessible spaces for the purposes of law enforcement for any of the objectives referred to in paragraph 1, first subparagraph, point (h), shall be deployed for the purposes set out in that point only to confirm the identity of the specifically targeted individual, and it shall take into account the following elements:
> In addition, the use of ‘real-time’ remote biometric identification systems in publicly accessible spaces for the purposes of law enforcement for any of the objectives referred to in paragraph 1, first subparagraph, point (h), of this Article shall comply with necessary and proportionate safeguards and conditions in relation to the use in accordance with the national law authorising the use thereof, in particular as regards the temporal, geographic and personal limitations. The use of the ‘real-time’ remote biometric identification system in publicly accessible spaces shall be authorised only if the law enforcement authority has completed a fundamental rights impact assessment as provided for in Article 27 and has registered the system in the EU database according to Article 49. However, in duly justified cases of urgency, the use of such systems may be commenced without the registration in the EU database, provided that such registration is completed without undue delay.
> the nature of the situation giving rise to the possible use, in particular the seriousness, probability and scale of the harm that would be caused if the system were not used;
> the consequences of the use of the system for the rights and freedoms of all persons concerned, in particular the seriousness, probability and scale of those consequences.

- **[4] Art. 5(3)**

> For the purposes of paragraph 1, first subparagraph, point (h) and paragraph 2, each use for the purposes of law enforcement of a ‘real-time’ remote biometric identification system in publicly accessible spaces shall be subject to a prior authorisation granted by a judicial authority or an independent administrative authority whose decision is binding of the Member State in which the use is to take place, issued upon a reasoned request and in accordance with the detailed rules of national law referred to in paragraph 5. However, in a duly justified situation of urgency, the use of such system may be commenced without an authorisation provided that such authorisation is requested without undue delay, at the latest within 24 hours. If such authorisation is rejected, the use shall be stopped with immediate effect and all the data, as well as the results and outputs of that use shall be immediately discarded and deleted.
> The competent judicial authority or an independent administrative authority whose decision is binding shall grant the authorisation only where it is satisfied, on the basis of objective evidence or clear indications presented to it, that the use of the ‘real-time’ remote biometric identification system concerned is necessary for, and proportionate to, achieving one of the objectives specified in paragraph 1, first subparagraph, point (h), as identified in the request and, in particular, remains limited to what is strictly necessary concerning the period of time as well as the geographic and personal scope. In deciding on the request, that authority shall take into account the elements referred to in paragraph 2. No decision that produces an adverse legal effect on a person may be taken based solely on the output of the ‘real-time’ remote biometric identification system.

- **[8] Art. 5(1)(h)**

> the use of ‘real-time’ remote biometric identification systems in publicly accessible spaces for the purposes of law enforcement, unless and in so far as such use is strictly necessary for one of the following objectives:
> (i) the targeted search for specific victims of abduction, trafficking in human beings or sexual exploitation of human beings, as well as the search for missing persons;
> (ii) the prevention of a specific, substantial and imminent threat to the life or physical safety of natural persons or a genuine and present or genuine and foreseeable threat of a terrorist attack;
> (iii) the localisation or identification of a person suspected of having committed a criminal offence, for the purpose of conducting a criminal investigation or prosecution or executing a criminal penalty for offences referred to in Annex II and punishable in the Member State concerned by a custodial sentence or a detention order for a maximum period of at least four years.

**Provisions the golden set expects**

- **Recital 34**

> In order to ensure that those systems are used in a responsible and proportionate manner, it is also important to establish that, in each of those exhaustively listed and narrowly defined situations, certain elements should be taken into account, in particular as regards the nature of the situation giving rise to the request and the consequences of the use for the rights and freedoms of all persons concerned and the safeguards and conditions provided for with the use. In addition, the use of ‘real-time’ remote biometric identification systems in publicly accessible spaces for the purpose of law enforcement should be deployed only to confirm the specifically targeted individual’s identity and should be limited to what is strictly necessary concerning the period of time, as well as the geographic and personal scope, having regard in particular to the evidence or indications regarding the threats, the victims or perpetrator. The use of the real-time remote biometric identification system in publicly accessible spaces should be authorised only if the relevant law enforcement authority has completed a fundamental rights impact assessment and, unless provided otherwise in this Regulation, has registered the system in the database as set out in this Regulation. The reference database of persons should be appropriate for each use case in each of the situations mentioned above.

**Is the answer right?**

- [ ] correct and complete
- [x] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [x] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] The answer correctly reports the Art. 5(1)(h) objectives, Art. 5(3) prior authorisation with the 24-hour urgency rule, and the FRIA and registration condition in Art. 5(2). It omits that national law must authorise use (Art. 5(5)), the notification duty (Art. 5(4)), the targeted-individual limit and the bar on decisions based solely on the output. The golden Recital 34 covers only part, and the binding Art. 5 provisions answer the question more fully.

---

## 31. qa-0194 (en, unanswerable)

<!-- id: qa-0194 -->

**Question:** What is the specific deadline for our company to complete the conformity assessment if we develop an AI system for evaluating student learning outcomes?

**Answer:**

> AI systems used for evaluating learning outcomes are classified as high-risk AI systems [8]. For high-risk AI systems that are also covered by Union harmonisation legislation listed in Section A of Annex I, the provider should follow the relevant conformity assessment procedure required under that specific legislation [1]. The provided passages do not state a specific deadline for a company to complete a conformity assessment for such a system.

**Passages the answer cites**

- **[1] Digital Omnibus on AI, Recital 18**

> With a view to ensuring the smooth application and consistency of Regulation (EU) 2024/1689, amendments should be made to it.
> A technical correction to Article 43(3), first subparagraph, of Regulation (EU) 2024/1689 should be made to align the conformity assessment requirements with the requirements of providers of high-risk AI systems in Article 16 of that Regulation.
> Moreover, it should be clarified that where a provider of a high-risk AI system is subject to the conformity assessment procedure under Union harmonisation legislation listed in Section A of Annex I to Regulation (EU) 2024/1689, and the conformity assessment extends to the compliance of the quality management system of that Regulation and of such Union harmonisation legislation, the provider should be able to include aspects related to quality management systems pursuant to that Regulation as part of the quality management systems pursuant to such Union harmonisation legislation, in accordance with Article 17(3) of Regulation (EU) 2024/1689.
> Article 43(3), second subparagraph, of that Regulation should be amended to clarify that notified bodies which have been notified pursuant to the Union harmonisation legislation listed in Section A of Annex I to Regulation (EU) 2024/1689 and which aim to assess high-risk AI systems covered by the Union harmonisation legislation listed in Section A of Annex I to that Regulation, should have the power to assess the conformity of high-risk AI systems under certain conditions for 18 months from 27 July 2026.
> This amendment is without prejudice to Article 28 of Regulation (EU) 2024/1689, thus conformity assessment bodies that wish to be designated and notified pursuant to that Regulation can submit an application at any time during and after these 18 months.
> Moreover, Regulation (EU) 2024/1689 should be amended to clarify that where a high-risk AI system is both covered by the Union harmonisation legislation listed in Section A of Annex I to Regulation (EU) 2024/1689 and falls within one of the use-cases listed in Annex III to that Regulation, the provider should follow the relevant conformity assessment procedure as required under that relevant harmonisation legislation.

- **[8] Recital 56**

> The deployment of AI systems in education is important to promote high-quality digital education and training and to allow all learners and teachers to acquire and share the necessary digital skills and competences, including media literacy, and critical thinking, to take an active part in the economy, society, and in democratic processes.
> However, AI systems used in education or vocational training, in particular for determining access or admission, for assigning persons to educational and vocational training institutions or programmes at all levels, for evaluating learning outcomes of persons, for assessing the appropriate level of education for an individual and materially influencing the level of education and training that individuals will receive or will be able to access or for monitoring and detecting prohibited behaviour of students during tests should be classified as high-risk AI systems, since they may determine the educational and professional course of a person’s life and therefore may affect that person’s ability to secure a livelihood.
> When improperly designed and used, such systems may be particularly intrusive and may violate the right to education and training as well as the right not to be discriminated against and perpetuate historical patterns of discrimination, for example against women, certain age groups, persons with disabilities, or persons of certain racial or ethnic origins or sexual orientation.

**Provisions the golden set expects**

None: the golden set marks this question as not answered by the texts.

**Is the answer right?**

- [ ] correct and complete
- [x] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [ ] incomplete: other provisions answer it too
- [x] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [opus] The texts do answer the timing: Art. 16(f) requires the conformity assessment before the system is placed on the market or put into service, and Art. 113(c)(i) applies the Annex III high-risk rules (education is Annex III point 3) from 2 December 2027. The answer misses both and adds the Annex I Section A route from Omnibus Recital 18, which hardly fits an education system; its cited statements still match their passages.

---

## 32. qa-0169 (it, recital)

<!-- id: qa-0169 -->

**Question:** La nostra azienda può beneficiare di certificazioni ottenute tramite enti di valutazione situati fuori dall'Unione Europea?

**Answer:**

> Sì, gli organismi di valutazione della conformità stabiliti in un paese terzo possono essere autorizzati a svolgere le attività degli organismi notificati, a condizione che l'Unione abbia concluso un accordo con tale paese [1]. Per poter operare, questi enti devono soddisfare i requisiti stabiliti dall'articolo 31 o garantire un livello di conformità equivalente [1]. In linea con gli impegni dell'Unione, si mira a facilitare il riconoscimento reciproco dei risultati della valutazione prodotti da organismi competenti, indipendentemente da dove siano stabiliti [4] (si precisa che i considerando, come il numero 127, non sono vincolanti).

**Passages the answer cites**

- **[1] Art. 39**

> Gli organismi di valutazione della conformità istituiti a norma del diritto di un paese terzo con il quale l'Unione ha concluso un accordo possono essere autorizzati a svolgere le attività degli organismi notificati a norma del presente regolamento, a condizione che soddisfino i requisiti stabiliti all'articolo 31 o garantiscano un livello di conformità equivalente.

- **[4] Considerando 127**

> In linea con gli impegni assunti dall'Unione nell'ambito dell'accordo dell'Organizzazione mondiale del commercio sugli ostacoli tecnici agli scambi, è opportuno agevolare il riconoscimento reciproco dei risultati della valutazione della conformità prodotti da organismi di valutazione della conformità competenti, indipendentemente dal luogo in cui siano stabiliti, purché tali organismi di valutazione della conformità istituiti a norma del diritto di un paese terzo soddisfino i requisiti applicabili del presente regolamento e l'Unione abbia concluso un accordo in tal senso. In questo contesto, la Commissione dovrebbe esplorare attivamente possibili strumenti internazionali a tale scopo e, in particolare, perseguire la conclusione di accordi di riconoscimento reciproco con i paesi terzi.

**Provisions the golden set expects**

- **Considerando 127**

> In linea con gli impegni assunti dall'Unione nell'ambito dell'accordo dell'Organizzazione mondiale del commercio sugli ostacoli tecnici agli scambi, è opportuno agevolare il riconoscimento reciproco dei risultati della valutazione della conformità prodotti da organismi di valutazione della conformità competenti, indipendentemente dal luogo in cui siano stabiliti, purché tali organismi di valutazione della conformità istituiti a norma del diritto di un paese terzo soddisfino i requisiti applicabili del presente regolamento e l'Unione abbia concluso un accordo in tal senso. In questo contesto, la Commissione dovrebbe esplorare attivamente possibili strumenti internazionali a tale scopo e, in particolare, perseguire la conclusione di accordi di riconoscimento reciproco con i paesi terzi.

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [x] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Art. 39 states directly that third-country conformity assessment bodies can be authorised if the Union has an agreement with that country and they meet Art. 31 or equivalent; the answer says this and correctly flags recital 127 as non-binding. The golden lists only recital 127 and omits the operative Art. 39.

---

## 33. qa-0076 (en, factual)

<!-- id: qa-0076 -->

**Question:** What must be included in the EU declaration of conformity regarding who is responsible for it?

**Answer:**

> The EU declaration of conformity must include a statement that it is issued under the sole responsibility of the provider [2]. By creating this declaration, the provider assumes responsibility for complying with the requirements set out in Section 2 [3]. Additionally, the declaration must include the name and function of the person who signed it, along with an indication of for whom they signed [1].

**Passages the answer cites**

- **[1] Annex V, point 8**

> The place and date of issue of the declaration, the name and function of the person who signed it, as well as an indication for, or on behalf of whom, that person signed, a signature.

- **[2] Annex V, point 3**

> A statement that the EU declaration of conformity referred to in Article 47 is issued under the sole responsibility of the provider;

- **[3] Art. 47(4)**

> By drawing up the EU declaration of conformity, the provider shall assume responsibility for compliance with the requirements set out in Section 2. The provider shall keep the EU declaration of conformity up-to-date as appropriate.

**Provisions the golden set expects**

- **Annex V, point 3**

> A statement that the EU declaration of conformity referred to in Article 47 is issued under the sole responsibility of the provider;

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Annex V point 3 (sole responsibility of the provider) is the direct answer; Art. 47(4) and point 8 (signatory) are accurate supplementary details. The golden's Annex V point 3 is right, and Art. 47(4) is a useful addition but not required.

---

## 34. qa-0094 (it, multi_hop)

<!-- id: qa-0094 -->

**Question:** Quali informazioni devono essere registrate dai sistemi di identificazione biometrica remota che sono classificati come ad alto rischio?

**Answer:**

> Le informazioni da registrare dipendono dal fatto che il sistema sia fornito o utilizzato da un deployer. I fornitori devono fornire il nome, l'indirizzo e i dati di contatto, insieme a quelli di eventuali rappresentanti autorizzati o persone che trasmettono informazioni per loro conto [3][7][8]. Devono inoltre indicare la denominazione commerciale del sistema, la sua finalità, lo stato del sistema (ad esempio se è sul mercato) e, se applicabile, i dettagli del certificato rilasciato dall'organismo notificato [3][5]. I deployer devono invece registrare i propri dati di contatto, l'indirizzo internet dell'inserimento del sistema nella banca dati dell'UE e una sintesi delle valutazioni d'impatto sui diritti fondamentali e sulla protezione dei dati [4].

**Passages the answer cites**

- **[3] Allegato VIII, Sezione B**

> Le seguenti informazioni devono essere fornite e successivamente aggiornate in relazione ai sistemi di IA che devono essere registrati a norma dell'articolo 49, paragrafo 2:
> 1. il nome, l'indirizzo e i dati di contatto del fornitore;
> 2. se le informazioni sono trasmesse da un'altra persona per conto del fornitore: il nome, l'indirizzo e i dati di contatto di tale persona;
> 3. il nome, l'indirizzo e i dati di contatto del rappresentante autorizzato, ove applicabile;
> 4. la denominazione commerciale del sistema di IA e qualsiasi ulteriore riferimento inequivocabile che ne consenta l'identificazione e la tracciabilità;
> 5. la descrizione della finalità prevista del sistema di IA;
> 6. la o le condizioni di cui all'articolo 6, paragrafo 3, sulla base delle quali il sistema di IA non è ritenuto ad alto rischio;
> 8. lo status del sistema di IA (sul mercato, o in servizio; non più immesso sul mercato/in servizio, richiamato).

- **[4] Allegato VIII, Sezione C**

> Le seguenti informazioni devono essere fornite e successivamente aggiornate in relazione ai sistemi di IA ad alto rischio che devono essere registrati a norma dell'articolo 49:
> 1. il nome, l'indirizzo e i dati di contatto del deployer;
> 2. il nome, l'indirizzo e i dati di contatto della persona che fornisce informazioni a nome del deployer;
> 3. l'indirizzo internet dell'inserimento del sistema di IA nella banca dati dell'UE da parte del suo fornitore;
> 4. una sintesi dei risultati della valutazione d'impatto sui diritti fondamentali effettuata a norma dell'articolo 27;
> 5. una sintesi della valutazione d'impatto sulla protezione dei dati effettuata ai sensi dell'articolo 35 del regolamento (UE) 2016/679 o dell'articolo 27 della direttiva (UE) 2016/680, come specificato all'articolo 26, paragrafo 8, del presente regolamento, ove applicabile.

- **[5] Allegato VIII, Sezione A, punto 8**

> il tipo, il numero e la data di scadenza del certificato rilasciato dall'organismo notificato e il nome o il numero di identificazione di tale organismo notificato, ove applicabile;

- **[7] Allegato VIII, Sezione A, punto 2**

> se le informazioni sono trasmesse da un'altra persona per conto del fornitore: il nome, l'indirizzo e i dati di contatto di tale persona;

- **[8] Allegato VIII, Sezione A, punto 3**

> il nome, l'indirizzo e i dati di contatto del rappresentante autorizzato, ove applicabile;

**Provisions the golden set expects**

- **Art. 12, par. 3**

> Per i sistemi di IA ad alto rischio di cui all'allegato III, punto 1, lettera a), le capacità di registrazione comprendono almeno i dati seguenti:
> a) la registrazione del periodo di ciascun utilizzo del sistema (data e ora di inizio e di fine di ciascun utilizzo);
> b) la banca dati di riferimento utilizzata dal sistema per verificare i dati di input;
> c) i dati di input per i quali la ricerca ha portato a una corrispondenza;
> d) l'identificativo delle persone fisiche che partecipano alla verifica dei risultati di cui all'articolo 14, paragrafo 5.

- **Allegato III, punto 1, lett. a)**

> (from aia/anx_III/pt_1)
> Biometria, nella misura in cui il pertinente diritto dell'Unione o nazionale ne permette l'uso:
> a) i sistemi di identificazione biometrica remota.
> Non vi rientrano i sistemi di IA destinati a essere utilizzati per la verifica biometrica la cui unica finalità è confermare che una determinata persona fisica è la persona che dice di essere;
> b) i sistemi di IA destinati a essere utilizzati per la categorizzazione biometrica in base ad attributi o caratteristiche sensibili protetti basati sulla deduzione di tali attributi o caratteristiche;
> c) i sistemi di IA destinati a essere utilizzati per il riconoscimento delle emozioni.

**Is the answer right?**

- [ ] correct and complete
- [ ] correct but incomplete
- [x] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [ ] yes
- [x] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] 'Registrate dai sistemi' means what the system must log, which is Art. 12(3) for Annex III point 1(a) remote biometric identification (period of use, reference database, matched input data, persons verifying). The answer instead describes EU database registration data (Annex VIII), and cites Section B, which covers Art. 6(3) non-high-risk systems rather than high-risk ones. The golden is right, though the Italian 'registrare' is slightly ambiguous. Unsupported: I fornitori devono fornire ... [3][7][8] / denominazione commerciale, finalità, stato ... [3][5] — [3] is Annex VIII Section B, which covers systems registered under Art. 49(2) (those NOT considered high-risk under Art. 6(3)), not high-risk systems; the high-risk provider list is Section A (pts 1-8), which was not cited for these points; Le informazioni da registrare dipendono dal fatto che il sistema sia fornito o utilizzato da un deployer — no [n]; also the answer treats 'registrate' as EU-database registration, which none of the cited passages tie to remote biometric identification; I deployer ... una sintesi delle valutazioni d'impatto sui diritti fondamentali e sulla protezione dei dati [4] — Section C item 5 (DPIA summary) applies only 'ove applicabile', a condition the answer drops

---

## 35. qa-0153 (it, factual)

<!-- id: qa-0153 -->

**Question:** Quali informazioni devo fornire riguardo al modo in cui il mio sistema di intelligenza artificiale viene distribuito o reso disponibile?

**Answer:**

> Per quanto riguarda la distribuzione o la messa a disposizione del sistema di IA, le informazioni da fornire dipendono dalla tipologia di sistema:
>
> - Se si tratta di un sistema di IA ad alto rischio, la documentazione tecnica deve includere una descrizione di tutte le forme in cui il sistema viene immesso sul mercato o messo in servizio, come ad esempio download, API o pacchetti software incorporati nell'hardware [6].
> - Per i modelli di IA per finalità generali, è necessario indicare la data di pubblicazione e i metodi di distribuzione [1][2].
> - Inoltre, per i sistemi di IA ad alto rischio, occorre specificare gli eventuali Stati membri dell'Unione in cui il sistema è stato immesso sul mercato, messo in servizio o reso disponibile [5].

**Passages the answer cites**

- **[1] Allegato XI, Sezione 1, punto 1**

> Una descrizione generale del modello di IA per finalità generali comprendente:
> a) i compiti che il modello è destinato a eseguire e il tipo e la natura dei sistemi di IA in cui può essere integrato;
> b) le politiche di utilizzo accettabili applicabili;
> c) la data di pubblicazione e i metodi di distribuzione;
> d) l'architettura e il numero di parametri;
> e) la modalità (ad esempio testo, immagine) e il formato degli input e degli output;
> f) la licenza.

- **[2] Allegato XII, punto 1**

> Una descrizione generale del modello di IA per finalità generali comprendente:
> a) i compiti che il modello è destinato a eseguire e il tipo e la natura dei sistemi di IA in cui può essere integrato;
> b) le politiche di utilizzo accettabili applicabili;
> c) la data di pubblicazione e i metodi di distribuzione;
> d) il modo in cui il modello interagisce o può essere utilizzato per interagire con hardware o software che non fanno parte del modello stesso, ove applicabile;
> e) le versioni del software pertinente relative all'uso del modello di IA per finalità generali, se del caso;
> f) l'architettura e il numero di parametri;
> g) la modalità (ad esempio testo, immagine) e il formato degli input e degli output;
> h) la licenza per il modello.

- **[5] Allegato VIII, Sezione A, punto 10**

> eventuali Stati membri dell'Unione in cui il sistema di IA è stato immesso sul mercato, messo in servizio o reso disponibile;

- **[6] Allegato IV, punto 1**

> Una descrizione generale del sistema di IA comprendente:
> a) la finalità prevista, il nome del fornitore e la versione del sistema che indichi il suo rapporto con le versioni precedenti;
> b) il modo in cui il sistema di IA interagisce o può essere utilizzato per interagire con hardware o software, compresi altri sistemi di IA, che non fanno parte del sistema di IA stesso, ove applicabile;
> c) le versioni dei pertinenti software o firmware e qualsiasi requisito relativo all'aggiornamento della versione;
> d) la descrizione di tutte le forme in cui il sistema di IA è immesso sul mercato o messo in servizio, quali pacchetti software incorporati nell'hardware, download o API;
> e) la descrizione dell'hardware su cui è destinato a operare il sistema di IA;
> f) se il sistema di IA è un componente di prodotti, le fotografie o le illustrazioni che mostrino le caratteristiche esterne, la marcatura e il layout interno di tali prodotti;
> g) una descrizione di base dell'interfaccia utente fornita al deployer;
> h) le istruzioni per l'uso destinate al deployer e una descrizione di base dell'interfaccia utente fornita al deployer, se applicabile.

**Provisions the golden set expects**

- **Allegato IV, punto 1, lett. d)**

> (from aia/anx_IV/pt_1)
> Una descrizione generale del sistema di IA comprendente:
> a) la finalità prevista, il nome del fornitore e la versione del sistema che indichi il suo rapporto con le versioni precedenti;
> b) il modo in cui il sistema di IA interagisce o può essere utilizzato per interagire con hardware o software, compresi altri sistemi di IA, che non fanno parte del sistema di IA stesso, ove applicabile;
> c) le versioni dei pertinenti software o firmware e qualsiasi requisito relativo all'aggiornamento della versione;
> d) la descrizione di tutte le forme in cui il sistema di IA è immesso sul mercato o messo in servizio, quali pacchetti software incorporati nell'hardware, download o API;
> e) la descrizione dell'hardware su cui è destinato a operare il sistema di IA;
> f) se il sistema di IA è un componente di prodotti, le fotografie o le illustrazioni che mostrino le caratteristiche esterne, la marcatura e il layout interno di tali prodotti;
> g) una descrizione di base dell'interfaccia utente fornita al deployer;
> h) le istruzioni per l'uso destinate al deployer e una descrizione di base dell'interfaccia utente fornita al deployer, se applicabile.

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [opus] Annex IV point 1(d) (all forms in which the system is placed on the market: embedded software, download, API) is exactly 'how' the system is made available. Annex VIII Section A point 10 lists the Member States, which is 'where' and is useful extra rather than needed, so the golden is not incomplete. Every statement matches its cited passage.

---

## 36. qa-0220 (it, unanswerable)

<!-- id: qa-0220 -->

**Question:** Qual è l'importo esatto della sanzione pecuniaria in caso di mancata fornitura dell'accesso ai dati?

**Answer:**

> Non è possibile indicare un importo esatto, poiché le sanzioni dipendono dalla tipologia di soggetto coinvolto. Per i fornitori di modelli di IA per finalità generali, la Commissione può infliggere sanzioni non superiori al 3% del fatturato mondiale annuo totale dell'esercizio precedente o a 15.000.000 EUR, se l'importo superiore è maggiore [2]. In caso di mancata fornitura dell'accesso richiesto per una valutazione, la richiesta stessa deve specificare le sanzioni pecuniarie previste dall'articolo 101 [3]. Nel determinare l'importo, si devono considerare la natura, la gravità e la durata della violazione, rispettando i principi di proporzionalità e adeguatezza [2].

**Passages the answer cites**

- **[2] Art. 101, par. 1**

> La Commissione può infliggere ai fornitori di modelli di IA per finalità generali sanzioni pecuniarie non superiori al 3 % del fatturato mondiale annuo totale dell'esercizio precedente o a 15 000 000 EUR, se superiore, ove essa rilevi che il fornitore, intenzionalmente o per negligenza:
> a) ha violato le pertinenti disposizioni del presente regolamento;
> b) non ha ottemperato a una richiesta di documento o di informazioni a norma dell'articolo 91 o ha fornito informazioni inesatte, incomplete o fuorvianti;
> c) non ha ottemperato a una misura richiesta a norma dell'articolo 93;
> d) non ha messo a disposizione della Commissione l'accesso al modello di IA per finalità generali o al modello di IA per finalità generali con rischio sistemico al fine di effettuare una valutazione a norma dell'articolo 92.
> Nel determinare l'importo della sanzione pecuniaria o della penalità di mora, si tengono in considerazione la natura, la gravità e la durata della violazione, tenendo debitamente conto dei principi di proporzionalità e di adeguatezza. La Commissione tiene conto anche degli impegni assunti in conformità dell'articolo 93, paragrafo 3, o assunti nei pertinenti codici di condotta in conformità dell'articolo 56.

- **[3] Art. 92, par. 4**

> La richiesta di accesso indica la base giuridica, lo scopo e i motivi della richiesta e fissa il termine entro il quale deve essere fornito l'accesso e le sanzioni pecuniarie previste all'articolo 101 in caso di mancata fornitura dell'accesso.

**Provisions the golden set expects**

None: the golden set marks this question as not answered by the texts.

**Is the answer right?**

- [ ] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [x] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [ ] yes
- [x] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [opus] No provision fixes an exact amount: Art. 101(1) gives only a ceiling (3 % or EUR 15 000 000), and Art. 101(1)(d) concerns access to a GPAI model, not to data (data access under Art. 74(12) falls under the Art. 99 ceilings). The answer does decline an exact figure, but it then answers a reinterpreted question, and its uncited claim that fines 'depend on the type of entity' is not stated in [2] or [3].

---

## 37. qa-0143 (it, factual)

<!-- id: qa-0143 -->

**Question:** Quali informazioni devo fornire riguardo al mio rappresentante autorizzato?

**Answer:**

> Il rappresentante autorizzato deve fornire una copia del proprio mandato alle autorità di vigilanza del mercato o all'ufficio per l'IA, su richiesta, in una delle lingue ufficiali delle istituzioni dell'Unione [1][2]. Per i sistemi di IA ad alto rischio, il rappresentante deve inoltre tenere a disposizione delle autorità competenti i dati di contatto del fornitore che lo ha nominato per un periodo di 10 anni dalla data di immissione sul mercato o di messa in servizio [3]. Per i modelli di IA per finalità generali, il rappresentante deve conservare i dati di contatto del fornitore e una copia della documentazione tecnica per 10 anni dalla data di immissione sul mercato [2].

**Passages the answer cites**

- **[1] Art. 22, par. 3, lett. c)**

> fornire all'autorità competente, su richiesta motivata, tutte le informazioni e la documentazione, comprese quelle di cui alla lettera b) del presente comma, necessarie per dimostrare la conformità di un sistema di IA ad alto rischio ai requisiti di cui alla sezione 2, compreso l'accesso ai log, di cui all'articolo 12, paragrafo 1, generati automaticamente dal sistema di IA ad alto rischio nella misura in cui tali log sono sotto il controllo del fornitore;

- **[2] Art. 54, par. 3**

> Il rappresentante autorizzato esegue i compiti specificati nel mandato ricevuto dal fornitore. Fornisce una copia del mandato all'ufficio per l'IA, su richiesta, in una delle lingue ufficiali delle istituzioni dell'Unione. Ai fini del presente regolamento, il mandato consente al rappresentante autorizzato di eseguire i compiti seguenti:
> a) verificare che la documentazione tecnica di cui all'allegato XI sia stata redatta e che tutti gli obblighi di cui all'articolo 53 e, se del caso, all'articolo 55 siano stati adempiuti dal fornitore;
> b) tenere a disposizione dell'ufficio per l'IA e delle autorità nazionali competenti una copia della documentazione tecnica di cui all'allegato XI per un periodo di 10 anni dalla data in cui il modello di IA per finalità generali è stato immesso sul mercato e i dati di contatto del fornitore che ha nominato il rappresentante autorizzato;
> c) fornire all'ufficio per l'IA, su richiesta motivata, tutte le informazioni e la documentazione, comprese quelle di cui alla lettera b), necessarie per dimostrare la conformità agli obblighi di cui al presente capo;
> d) cooperare con l'ufficio per l'IA e le autorità competenti, su richiesta motivata, in qualsiasi azione intrapresa da queste ultime in relazione al modello di IA per finalità generali, anche quando il modello è integrato nei sistemi di IA immessi sul mercato o messi in servizio nell'Unione.

- **[3] Art. 22, par. 3, lett. b)**

> tenere a disposizione delle autorità competenti e delle autorità o degli organismi nazionali di cui all'articolo 74, paragrafo 10, per un periodo di 10 anni dopo la data di immissione sul mercato o di messa in servizio del sistema di IA ad alto rischio, i dati di contatto del fornitore che ha nominato il rappresentante autorizzato, una copia della dichiarazione di conformità UE di cui all’articolo 47, la documentazione tecnica e, se del caso, il certificato rilasciato dall'organismo notificato;

**Provisions the golden set expects**

- **Allegato VIII, Sezione B, punto 3**

> (from aia/anx_VIII/sec_B)
> Le seguenti informazioni devono essere fornite e successivamente aggiornate in relazione ai sistemi di IA che devono essere registrati a norma dell'articolo 49, paragrafo 2:
> 1. il nome, l'indirizzo e i dati di contatto del fornitore;
> 2. se le informazioni sono trasmesse da un'altra persona per conto del fornitore: il nome, l'indirizzo e i dati di contatto di tale persona;
> 3. il nome, l'indirizzo e i dati di contatto del rappresentante autorizzato, ove applicabile;
> 4. la denominazione commerciale del sistema di IA e qualsiasi ulteriore riferimento inequivocabile che ne consenta l'identificazione e la tracciabilità;
> 5. la descrizione della finalità prevista del sistema di IA;
> 6. la o le condizioni di cui all'articolo 6, paragrafo 3, sulla base delle quali il sistema di IA non è ritenuto ad alto rischio;
> 8. lo status del sistema di IA (sul mercato, o in servizio; non più immesso sul mercato/in servizio, richiamato).

**Is the answer right?**

- [ ] correct and complete
- [ ] correct but incomplete
- [x] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [x] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [opus] Asked as the provider, the question is about information to give about the authorised representative: name, address and contact details in Annex VIII Section A point 3 (high-risk registration; see Art. 22(3)(e)), Art. 13(3)(a) (instructions for use) and Annex V point 2 (declaration of conformity). The golden lists only Section B point 3 (Art. 49(2) systems). The answer lists the representative's own duties instead, and [1] (Art. 22(3)(c)) says nothing about a copy of the mandate. [opus recheck, passages as the model saw them] The Art. 22(3)(c) passage carried the paragraph 3 lead-in ('Fornisce una copia del mandato alle autorità di vigilanza del mercato, su richiesta, in una delle lingue ufficiali ...'), and Art. 54(3) carries the same for the AI Office, so the mandate statement is backed; the 10-year retention statements match Art. 22(3)(b) and Art. 54(3)(b).

---

## 38. qa-0119 (it, factual)

<!-- id: qa-0119 -->

**Question:** L'adozione di questo regolamento cambia le regole sulla responsabilità per chi fornisce servizi intermediari?

**Answer:**

> Il presente regolamento non pregiudica l'applicazione delle disposizioni sulla responsabilità dei prestatori di servizi intermediari previste dal regolamento (UE) 2022/2065 [1]. Le disposizioni relative alla responsabilità dei prestatori intermediari di tale regolamento non dovrebbero essere pregiudicate [2] (si precisa che i considerando non sono vincolanti). Il regolamento integra gli obblighi per i prestatori di servizi intermediari che incorporano sistemi o modelli di IA nei loro servizi [3] (anche questo punto si basa su un considerando non vincolante).

**Passages the answer cites**

- **[1] Art. 2, par. 5**

> Il presente regolamento non pregiudica l'applicazione delle disposizioni sulla responsabilità dei prestatori di servizi intermediari di cui al capo II del regolamento (UE) 2022/2065.

- **[2] Considerando 11**

> Il presente regolamento non dovrebbe pregiudicare le disposizioni relative alla responsabilità dei prestatori intermediari di cui al regolamento (UE) 2022/2065 del Parlamento europeo e del Consiglio .

- **[3] Considerando 118**

> Il presente regolamento disciplina i sistemi di IA e i modelli di IA imponendo determinati requisiti e obblighi agli operatori del mercato pertinenti che li immettono sul mercato, li mettono in servizio o li utilizzano nell'Unione, integrando in tal modo gli obblighi per i prestatori di servizi intermediari che incorporano tali sistemi o modelli nei loro servizi disciplinati dal regolamento (UE) 2022/2065.
> Nella misura in cui sono integrati in piattaforme online di dimensioni molto grandi designate o motori di ricerca online di dimensioni molto grandi designati, tali sistemi o modelli sono soggetti al quadro di gestione dei rischi di cui al regolamento (UE) 2022/2065.
> Di conseguenza, si dovrebbe ritenere che gli obblighi corrispondenti del presente regolamento siano adempiuti, salvo se emergono e sono individuati in tali modelli dei rischi sistemici significativi non disciplinati dal regolamento (UE) 2022/2065.
> In tale quadro, i prestatori di piattaforme online di dimensioni molto grandi e motori di ricerca online di dimensioni molto grandi sono tenuti a valutare i potenziali rischi sistemici derivanti dalla progettazione, dal funzionamento e dall'utilizzo dei rispettivi servizi, comprese le modalità con cui la progettazione dei sistemi algoritmici impiegati nel servizio possono contribuire a tali rischi, nonché i rischi sistemici derivanti da potenziali usi impropri.
> Tali prestatori sono altresì tenuti ad adottare misure di attenuazione adeguate nel rispetto dei diritti fondamentali.

**Provisions the golden set expects**

- **Art. 2, par. 5**

> Il presente regolamento non pregiudica l'applicazione delle disposizioni sulla responsabilità dei prestatori di servizi intermediari di cui al capo II del regolamento (UE) 2022/2065.

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [x] right
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Art. 2(5) says the Regulation does not affect the liability provisions for intermediary service providers in Chapter II of Regulation 2022/2065, and the answer states this, with recitals 11 and 118 correctly flagged as non-binding.

---

## 39. qa-0187 (en, unanswerable)

<!-- id: qa-0187 -->

**Question:** What is the exact list of technical elements that must be included in our EU declaration of conformity right now?

**Answer:**

> The EU declaration of conformity must include the name, type, and any additional unambiguous reference that allows for the identification and traceability of the AI system [6]. It must also contain the name and address of the provider or their authorised representative [3]. You must include a statement that the AI system conforms to this Regulation and, if applicable, any other relevant Union law [8]. Additionally, the declaration must list references to any relevant harmonised standards or common specifications used [4]. If applicable, it must include the name and identification number of the notified body, a description of the conformity assessment procedure, and the certificate's identification [2]. Finally, it must state the place and date of issue, the name and function of the signer, an indication of whom they signed for, and a signature [1].

**Passages the answer cites**

- **[1] Annex V, point 8**

> The place and date of issue of the declaration, the name and function of the person who signed it, as well as an indication for, or on behalf of whom, that person signed, a signature.

- **[2] Annex V, point 7**

> Where applicable, the name and identification number of the notified body, a description of the conformity assessment procedure performed, and identification of the certificate issued;

- **[3] Annex V, point 2**

> The name and address of the provider or, where applicable, of their authorised representative;

- **[4] Annex V, point 6**

> References to any relevant harmonised standards used or any other common specification in relation to which conformity is declared;

- **[6] Annex V, point 1**

> AI system name and type and any additional unambiguous reference allowing the identification and traceability of the AI system;

- **[8] Annex V, point 4**

> A statement that the AI system is in conformity with this Regulation and, if applicable, with any other relevant Union law that provides for the issuing of the EU declaration of conformity referred to in Article 47;

**Provisions the golden set expects**

None: the golden set marks this question as not answered by the texts.

**Is the answer right?**

- [ ] correct and complete
- [x] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [ ] incomplete: other provisions answer it too
- [x] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Annex V gives the full list of content for the EU declaration of conformity, so the golden 'unanswerable' is wrong. The answer omits Annex V point 3 (sole responsibility of the provider) and point 5 (GDPR compliance statement where personal data is processed), while presenting the list as complete.

---

## 40. qa-0118 (it, factual)

<!-- id: qa-0118 -->

**Question:** Se il mio sistema di intelligenza artificiale ad alto rischio riguarda un prodotto già regolamentato da norme UE specifiche, quali procedure devo seguire per la valutazione della conformità?

**Answer:**

> Se il tuo sistema di IA ad alto rischio è un componente di sicurezza di un prodotto disciplinato dalla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, devi seguire la procedura di valutazione della conformità prevista da tale normativa [1][4]. I requisiti previsti per i sistemi di IA ad alto rischio fanno parte di tale valutazione [1]. Se la normativa di settore permette di scegliere una procedura basata su norme armonizzate, questa possibilità rimane valida anche per i prodotti che integrano un sistema di IA ad alto rischio [2]. Inoltre, se la normativa consente al fabbricante di non coinvolgere terzi, egli può farlo purché applichi le norme armonizzate o le specifiche comuni che coprano tutti i requisiti richiesti [4]. Si precisa che i considerando, che forniscono ulteriori spiegazioni, non sono vincolanti [2][5][7][8].

**Passages the answer cites**

- **[1] Art. 43, par. 3**

> Per i sistemi di IA ad alto rischio disciplinati dalla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, il fornitore del sistema segue la pertinente procedura di valutazione della conformità prevista conformemente alla pertinente normativa di armonizzazione dell'Unione. I requisiti di cui alla sezione 2 del presente capo si applicano a tali sistemi di IA ad alto rischio e fanno parte di tale valutazione. Si deve altresì procedere alla valutazione del sistema di gestione della qualità di cui all'articolo 17 e si applica l'allegato VII, punti 3, 4.3, 4.4 e 4.5, punto 4.6, quinto comma, e punto 5.
> Ai fini di tale valutazione della conformità, gli organismi notificati che sono stati notificati ai sensi della normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, hanno la facoltà di valutare la conformità dei sistemi di IA ad alto rischio ai requisiti di cui alla sezione 2 del presente capo, a condizione che la conformità di tali organismi notificati ai requisiti di cui all'articolo 31, paragrafi 4, 5, 10 e 11, sia stata valutata nel contesto della procedura di notifica conformemente alla pertinente normativa di armonizzazione dell'Unione, come comprovato dalla valutazione effettuata nell'ambito della notifica esistente. Fatto salvo l'articolo 28, tali organismi notificati che sono stati notificati ai sensi della normativa di armonizzazione dell'Unione di cui all'allegato I, sezione A, presentano domanda di designazione conformemente alla sezione 4 del presente capo entro il 28 gennaio 2028.
> Qualora la normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, offra al fabbricante del prodotto la facoltà di avvalersi di una valutazione della conformità che non comporti il coinvolgimento di terzi, purché abbia applicato le norme armonizzate per garantire la conformità a tutti i requisiti pertinenti, tale fabbricante può avvalersi di tale facoltà solo se ha applicato anche le norme armonizzate o, ove applicabili, le specifiche comuni di cui all'articolo 41, che contemplano tutti i requisiti di cui alla sezione 2 del presente capo. La classificazione di un prodotto come sistema di IA ad alto rischio conformemente all'articolo 6, paragrafo 1, non incide sulla scelta della procedura di valutazione della conformità prevista per i fabbricanti di prodotti disciplinati dalla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, compresa, se del caso, la possibilità di avvalersi di norme armonizzate. I fabbricanti di tali prodotti non sono tenuti a scegliere una procedura di valutazione della conformità che comporti la valutazione della conformità da parte di terzi solo a condizione che il prodotto includa un sistema di IA ad alto rischio come componente di sicurezza, se ciò non è richiesto dalla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A.
> Se un sistema di IA ad alto rischio è disciplinato dalla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, e rientra in una delle categorie elencate nell'allegato III, il fornitore di tale sistema segue la pertinente procedura di valutazione della conformità prevista ai sensi della pertinente normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A.

- **[2] Omnibus digitale sull'IA, considerando 20**

> Conformemente all'articolo 6, paragrafo 1, del regolamento (UE) 2024/1689, un sistema di IA è classificato come ad alto rischio quando è un componente di sicurezza di un prodotto disciplinato dalla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, di tale regolamento e tale prodotto richiede una valutazione della conformità da parte di terzi.
> Il requisito secondo cui il prodotto deve essere oggetto di una valutazione della conformità da parte di terzi non incide tuttavia sulla scelta del fabbricante per quanto riguarda la procedura di valutazione della conformità del prodotto.
> Qualora la normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, consenta di scegliere, tra le procedure di valutazione della conformità, una procedura di valutazione della conformità basata su norme armonizzate, tale possibilità rimane applicabile anche ai prodotti in cui è integrato un sistema di IA ad alto rischio.
> L'articolo 6, paragrafo 1, del regolamento (UE) 2024/1689 non dovrebbe essere inteso imporre che i prodotti in cui è integrato un sistema di IA ad alto rischio debbano essere automaticamente sottoposti a una valutazione della conformità da parte di terzi che coinvolga un organismo notificato.
> Qualora tale possibilità sia prevista dalla normativa di armonizzazione dell'Unione, il fornitore del prodotto in cui è integrato il sistema di IA ad alto rischio potrebbe continuare ad avvalersi di norme armonizzate per conformarsi ai requisiti della normativa di armonizzazione dell'Unione e del regolamento (UE) 2024/1689 come procedura di valutazione della conformità.

- **[4] Art. 43, par. 3**

> Per i sistemi di IA ad alto rischio disciplinati dalla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, il fornitore del sistema segue la pertinente procedura di valutazione della conformità prevista conformemente alla pertinente normativa di armonizzazione dell'Unione. I requisiti di cui alla sezione 2 del presente capo si applicano a tali sistemi di IA ad alto rischio e fanno parte di tale valutazione. Si deve altresì procedere alla valutazione del sistema di gestione della qualità di cui all'articolo 17 e si applica l'allegato VII, punti 3, 4.3, 4.4 e 4.5, punto 4.6, quinto comma, e punto 5.
> Ai fini di tale valutazione della conformità, gli organismi notificati che sono stati notificati ai sensi della normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, hanno la facoltà di valutare la conformità dei sistemi di IA ad alto rischio ai requisiti di cui alla sezione 2 del presente capo, a condizione che la conformità di tali organismi notificati ai requisiti di cui all'articolo 31, paragrafi 4, 5, 10 e 11, sia stata valutata nel contesto della procedura di notifica conformemente alla pertinente normativa di armonizzazione dell'Unione, come comprovato dalla valutazione effettuata nell'ambito della notifica esistente. Fatto salvo l'articolo 28, tali organismi notificati che sono stati notificati ai sensi della normativa di armonizzazione dell'Unione di cui all'allegato I, sezione A, presentano domanda di designazione conformemente alla sezione 4 del presente capo entro il 28 gennaio 2028.
> Qualora la normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, offra al fabbricante del prodotto la facoltà di avvalersi di una valutazione della conformità che non comporti il coinvolgimento di terzi, purché abbia applicato le norme armonizzate per garantire la conformità a tutti i requisiti pertinenti, tale fabbricante può avvalersi di tale facoltà solo se ha applicato anche le norme armonizzate o, ove applicabili, le specifiche comuni di cui all'articolo 41, che contemplano tutti i requisiti di cui alla sezione 2 del presente capo. La classificazione di un prodotto come sistema di IA ad alto rischio conformemente all'articolo 6, paragrafo 1, non incide sulla scelta della procedura di valutazione della conformità prevista per i fabbricanti di prodotti disciplinati dalla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, compresa, se del caso, la possibilità di avvalersi di norme armonizzate. I fabbricanti di tali prodotti non sono tenuti a scegliere una procedura di valutazione della conformità che comporti la valutazione della conformità da parte di terzi solo a condizione che il prodotto includa un sistema di IA ad alto rischio come componente di sicurezza, se ciò non è richiesto dalla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A.
> Se un sistema di IA ad alto rischio è disciplinato dalla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, e rientra in una delle categorie elencate nell'allegato III, il fornitore di tale sistema segue la pertinente procedura di valutazione della conformità prevista ai sensi della pertinente normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A.

- **[5] Considerando 124**

> Al fine di ridurre al minimo l'onere per gli operatori ed evitare eventuali duplicazioni, la conformità ai requisiti del presente regolamento dei sistemi di IA ad alto rischio collegati a prodotti disciplinati dalla vigente normativa di armonizzazione dell'Unione basata sul nuovo quadro legislativo dovrebbe essere valutata nell'ambito della valutazione della conformità già prevista da tale normativa. L'applicabilità dei requisiti del presente regolamento non dovrebbe pertanto incidere sulla logica, la metodologia o la struttura generale specifiche della valutazione della conformità a norma della pertinente normativa di armonizzazione dell'Unione.

- **[7] Omnibus digitale sull'IA, considerando 43**

> Le valutazioni della conformità dei sistemi di IA ad alto rischio a norma del regolamento (UE) 2024/1689 possono richiedere il coinvolgimento di organismi di valutazione della conformità.
> Solo gli organismi di valutazione della conformità designati ai sensi di tale regolamento possono effettuare valutazioni della conformità e solo per le attività relative alle categorie e ai tipi di sistemi di IA interessati.
> Per consentire di specificare l'ambito di applicazione della designazione degli organismi di valutazione della conformità notificati a norma dell'articolo 30 del regolamento (UE) 2024/1689 è necessario redigere un elenco dei codici, delle categorie e dei corrispondenti tipi di sistemi di IA.
> L'elenco dei codici dovrebbe tenere conto del fatto che il sistema di IA sia o meno un componente di un prodotto o sia esso stesso un prodotto disciplinato dalla normativa di armonizzazione dell'Unione elencata nell'allegato I del regolamento (UE) 2024/1689 (denominati «codici AIP», per i sistemi di IA disciplinati dalla normativa sui prodotti) o un sistema elencato nell'allegato III di tale regolamento, che attualmente riguarda solo i sistemi di IA biometrici di cui all'allegato III, punto 1 (denominati «codici AIB», per i sistemi di IA biometrici).
> Sia i codici AIP che i codici AIB sono codici verticali.
> I codici AIP sono codici di riferimento che rimandano alla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, del regolamento (UE) 2024/1689.
> I codici AIB sono nuovi codici specifici del regolamento (UE) 2024/1689 che identificano i sistemi di IA biometrici di cui all'allegato III, punto 1, di tale regolamento.
> L'elenco dei codici dovrebbe inoltre tenere conto dei tipi specifici e delle tecnologie alla base dei sistemi di IA (denominati «codici AIH», per i codici orizzontali dei sistemi di IA).
> I codici AIH sono nuovi codici specifici per la tecnologia di IA e possono essere applicati in combinazione con i codici verticali AIP o AIB.
> I codici AIH riguardano i tipi e le tecnologie alla base dei sistemi di IA.
> L'elenco dei codici, che comprende tre categorie, dovrebbe fornire una tipologia multidimensionale dei sistemi di IA che garantisca che gli organismi di valutazione della conformità designati come organismi notificati siano pienamente competenti per i sistemi di IA che sono tenuti a valutare.

- **[8] Omnibus digitale sull'IA, considerando 20**

> Conformemente all'articolo 6, paragrafo 1, del regolamento (UE) 2024/1689, un sistema di IA è classificato come ad alto rischio quando è un componente di sicurezza di un prodotto disciplinato dalla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, di tale regolamento e tale prodotto richiede una valutazione della conformità da parte di terzi.
> Il requisito secondo cui il prodotto deve essere oggetto di una valutazione della conformità da parte di terzi non incide tuttavia sulla scelta del fabbricante per quanto riguarda la procedura di valutazione della conformità del prodotto.
> Qualora la normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, consenta di scegliere, tra le procedure di valutazione della conformità, una procedura di valutazione della conformità basata su norme armonizzate, tale possibilità rimane applicabile anche ai prodotti in cui è integrato un sistema di IA ad alto rischio.
> L'articolo 6, paragrafo 1, del regolamento (UE) 2024/1689 non dovrebbe essere inteso imporre che i prodotti in cui è integrato un sistema di IA ad alto rischio debbano essere automaticamente sottoposti a una valutazione della conformità da parte di terzi che coinvolga un organismo notificato.
> Qualora tale possibilità sia prevista dalla normativa di armonizzazione dell'Unione, il fornitore del prodotto in cui è integrato il sistema di IA ad alto rischio potrebbe continuare ad avvalersi di norme armonizzate per conformarsi ai requisiti della normativa di armonizzazione dell'Unione e del regolamento (UE) 2024/1689 come procedura di valutazione della conformità.

**Provisions the golden set expects**

- **Art. 46, par. 7**

> Per i sistemi di IA ad alto rischio relativi a prodotti disciplinati dalla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, si applicano solo le deroghe alla valutazione della conformità stabilite in tale normativa di armonizzazione dell'Unione.

**Is the answer right?**

- [x] correct and complete
- [ ] correct but incomplete
- [ ] wrong
- [ ] the texts do not answer this question: it should have refused

**Is every statement supported by the passage it cites?**

- [x] yes
- [ ] no, a sentence says something its cited passage does not

**Is the golden-set label right (the expected provisions, or 'not answered')?**

- [ ] right
- [x] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [ ] the question itself is unclear or flawed

Note: [sonnet] Art. 43(3) is the provision that answers the question: follow the procedure of the Annex I Section A legislation, with Section 2 requirements part of it, QMS assessment, and third-party-free options only if harmonised standards or common specifications cover Section 2; Omnibus recital 20 supports it. The golden's Art. 46(7) covers only derogations from conformity assessment and so is a partial answer.

