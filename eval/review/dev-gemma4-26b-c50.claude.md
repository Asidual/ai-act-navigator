# Answer review (Claude agents: two Sonnet reviewers per answer, doubtful items decided by Opus; not a person): dev-gemma4-26b-c50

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

<!-- golden_sha256: 4f51fe1cc468b8324f81ea8177c72a61debc93ee45ce6eda05aa81a28005df87 -->

---

## 1. qa-0063 (en, factual)

<!-- id: qa-0063 -->

**Question:** Do we need to use an external organization to check if our high-risk AI system complies with the rules?

**Answer:**

> As a general rule, the conformity assessment of high-risk AI systems should be carried out by the provider under their own responsibility [1]. However, an exception exists for AI systems intended to be used for biometrics, which may require third-party conformity assessment [1]. For high-risk AI systems that are subject to such third-party assessments, the AI Office is responsible for the assessments and tests [2]. The Commission may entrust these tasks to notified bodies, which act on behalf of the Commission [2]. Notified bodies are required to verify the conformity of high-risk AI systems according to specific procedures [5].

**Passages the answer cites**

- **[1] Recital 125**

> AI Act › Recital 125
> Given the complexity of high-risk AI systems and the risks that are associated with them, it is important to develop an adequate conformity assessment procedure for high-risk AI systems involving notified bodies, so-called third party conformity assessment. However, given the current experience of professional pre-market certifiers in the field of product safety and the different nature of risks involved, it is appropriate to limit, at least in an initial phase of application of this Regulation, the scope of application of third-party conformity assessment for high-risk AI systems other than those related to products. Therefore, the conformity assessment of such systems should be carried out as a general rule by the provider under its own responsibility, with the only exception of AI systems intended to be used for biometrics.

- **[2] Art. 75(1e)**

> AI Act › Article 75 › Market surveillance and control of AI systems and mutual assistance › paragraph 1e
> The AI Office shall be responsible for conformity assessments and tests of AI systems referred to in paragraph 1 of this Article that are classified as high-risk and subject to a third-party conformity assessment pursuant to Article 43 before such AI systems are placed on the market or put into service. Those tests and assessments shall verify that the systems comply with the relevant requirements of this Regulation and may be placed on the market or put into service in the Union in accordance with this Regulation. The Commission shall entrust the performance of those tests or assessments to notified bodies designated in accordance with this Regulation, in which case the notified body shall act on behalf of the Commission. If a notified body to which the Commission has delegated tasks under this paragraph does not perform those tasks adequately, the Commission may withdraw the delegation with immediate effect.
> The fees for testing and assessment activities shall be levied on the provider of a high-risk AI system who has applied for a third-party conformity assessment to the Commission. The provider shall pay the costs related to the services entrusted by the Commission to the notified bodies in accordance with this Article directly to the notified body.

- **[5] Art. 34(1)**

> AI Act › Article 34 › Operational obligations of notified bodies › paragraph 1
> Notified bodies shall verify the conformity of high-risk AI systems in accordance with the conformity assessment procedures set out in Article 43.

**Provisions the golden set expects**

- **Art. 43(1)**

> For high-risk AI systems listed in point 1 of Annex III, where, in demonstrating the compliance of a high-risk AI system with the requirements set out in Section 2, the provider has applied harmonised standards referred to in Article 40, or, where applicable, common specifications referred to in Article 41, the provider shall opt for one of the following conformity assessment procedures based on:
> In demonstrating the compliance of a high-risk AI system with the requirements set out in Section 2, the provider shall follow the conformity assessment procedure set out in Annex VII where:
> For the purposes of the conformity assessment procedure referred to in Annex VII, the provider may choose any of the notified bodies. However, where the high-risk AI system is intended to be put into service by law enforcement, immigration or asylum authorities or by Union institutions, bodies, offices or agencies, the market surveillance authority referred to in Article 74(8) or (9), as applicable, shall act as a notified body.
> the internal control referred to in Annex VI; or
> harmonised standards referred to in Article 40 do not exist, and common specifications referred to in Article 41 are not available;
> the assessment of the quality management system and the assessment of the technical documentation, with the involvement of a notified body, referred to in Annex VII.
> the provider has not applied, or has applied only part of, the harmonised standard;
> the common specifications referred to in point (a) exist, but the provider has not applied them;
> one or more of the harmonised standards referred to in point (a) has been published with a restriction, and only on the part of the standard that was restricted.

- **Art. 43(2)**

> AI Act › Article 43 › Conformity assessment › paragraph 2
> For high-risk AI systems referred to in points 2 to 8 of Annex III, providers shall follow the conformity assessment procedure based on internal control as referred to in Annex VI, which does not provide for the involvement of a notified body.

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

Note: [sonnet] Art. 75(1e) applies only to AI systems under exclusive AI Office supervision (Art. 75(1)), yet the answer presents it as the general rule, and it never says that Art. 43(2) means internal control for Annex III points 2-8 or that Art. 43(3) requires the product-law procedure (often notified body) for Annex I Section A systems. The golden set omits Art. 43(3). Unsupported: For high-risk AI systems that are subject to such third-party assessments, the AI Office is responsible for the assessments and tests [2] — Art. 75(1e) applies only to AI systems referred to in Art. 75(1) (GPAI-based systems from the same provider, and systems integrated in VLOPs/VLOSEs); the answer generalises it to all high-risk systems needing third-party assessment.; The Commission may entrust these tasks to notified bodies [2] — the passage says the Commission 'shall entrust' them (obligation, not option), again only within the Art. 75(1) scope.

---

## 2. qa-0214 (it, unanswerable)

<!-- id: qa-0214 -->

**Question:** Qual è la procedura esatta per presentare la documentazione tecnica relativa alla descrizione del modello di IA alle autorità competenti?

**Answer:**

> I fornitori di modelli di IA per finalità generali devono redigere e mantenere aggiornata la documentazione tecnica, che include il processo di addestramento, di prova e i risultati della valutazione [7]. Tale documentazione deve contenere almeno le informazioni specificate nell'allegato XI, in modo da poter essere trasmessa su richiesta all'ufficio per l'IA e alle autorità nazionali competenti [7]. I considerando, che non sono vincolanti, suggeriscono che la documentazione dovrebbe essere preparata per essere messa a disposizione di tali autorità su richiesta [4].

**Passages the answer cites**

- **[4] Considerando 101**

> AI Act › Considerando 101
> I fornitori di modelli di IA per finalità generali hanno un ruolo e una responsabilità particolari lungo la catena del valore dell'IA, poiché i modelli che forniscono possono costituire la base per una serie di sistemi a valle, spesso forniti da fornitori a valle che richiedono una buona comprensione dei modelli e delle loro capacità, sia per consentire l'integrazione di tali modelli nei loro prodotti, sia per adempiere i rispettivi obblighi a norma del presente regolamento o di altri regolamenti. È pertanto opportuno prevedere misure di trasparenza proporzionate, tra cui la redazione e l'aggiornamento della documentazione e la fornitura di informazioni sul modello di IA per finalità generali ai fini del suo utilizzo da parte dei fornitori a valle. La documentazione tecnica dovrebbe essere preparata e tenuta aggiornata dal fornitore del modello di IA per finalità generali allo scopo di metterla a disposizione, su richiesta, dell'ufficio per l'IA e delle autorità nazionali competenti. La serie minima di elementi da includere in tale documentazione dovrebbe essere stabilita in specifici allegati del presente regolamento. Alla Commissione dovrebbe essere conferito il potere di modificare tali allegati mediante atti delegati alla luce degli sviluppi tecnologici in evoluzione.

- **[7] Art. 53, par. 1, lett. a)**

> AI Act › Articolo 53 › Obblighi dei fornitori di modelli di IA per finalità generali › paragrafo 1 › lettera a)
> I fornitori di modelli di IA per finalità generali:
> redigono e mantengono aggiornata la documentazione tecnica del modello, compresi il processo di addestramento e prova e i risultati della sua valutazione, che contiene almeno le informazioni di cui all'allegato XI affinché possa essere trasmessa, su richiesta, all'ufficio per l'IA e alle autorità nazionali competenti;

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

Note: [opus] Art. 53(1)(a) and Art. 91(1),(4),(5) only say the GPAI documentation (Annex XI) is supplied upon request, with the request stating content and deadline; no exact submission procedure is laid down. The answer is faithful to its passages but answers a different question instead of saying the texts do not set a procedure.

---

## 3. qa-0066 (en, factual)

<!-- id: qa-0066 -->

**Question:** What is the main purpose of Regulation (EU) 2019/817?

**Answer:**

> The main purpose of Regulation (EU) 2019/817 is to establish a framework for interoperability between EU information systems in the field of borders and visa [1].

**Passages the answer cites**

- **[1] Annex X, point 7**

> AI Act › Annex X › 7. Interoperability
> (a) Regulation (EU) 2019/817 of the European Parliament and of the Council of 20 May 2019 on establishing a framework for interoperability between EU information systems in the field of borders and visa and amending Regulations (EC) No 767/2008, (EU) 2016/399, (EU) 2017/2226, (EU) 2018/1240, (EU) 2018/1726 and (EU) 2018/1861 of the European Parliament and of the Council and Council Decisions 2004/512/EC and 2008/633/JHA (OJ L 135, 22.5.2019, p. 27).
> (b) Regulation (EU) 2019/818 of the European Parliament and of the Council of 20 May 2019 on establishing a framework for interoperability between EU information systems in the field of police and judicial cooperation, asylum and migration and amending Regulations (EU) 2018/1726, (EU) 2018/1862 and (EU) 2019/816 (OJ L 135, 22.5.2019, p. 85).

**Provisions the golden set expects**

- **Annex X, point 7(a)**

> (from aia/anx_X/pt_7)
> AI Act › Annex X › 7. Interoperability
> (a) Regulation (EU) 2019/817 of the European Parliament and of the Council of 20 May 2019 on establishing a framework for interoperability between EU information systems in the field of borders and visa and amending Regulations (EC) No 767/2008, (EU) 2016/399, (EU) 2017/2226, (EU) 2018/1240, (EU) 2018/1726 and (EU) 2018/1861 of the European Parliament and of the Council and Council Decisions 2004/512/EC and 2008/633/JHA (OJ L 135, 22.5.2019, p. 27).
> (b) Regulation (EU) 2019/818 of the European Parliament and of the Council of 20 May 2019 on establishing a framework for interoperability between EU information systems in the field of police and judicial cooperation, asylum and migration and amending Regulations (EU) 2018/1726, (EU) 2018/1862 and (EU) 2019/816 (OJ L 135, 22.5.2019, p. 85).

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

Note: [opus] Annex X point 7(a) gives the official title of Regulation (EU) 2019/817, which states its purpose (a framework for interoperability between EU information systems on borders and visa); the answer restates it faithfully.

---

## 4. qa-0021 (en, factual)

<!-- id: qa-0021 -->

**Question:** What can authorities do if an AI system operator fails to fix a problem in a timely manner?

**Answer:**

> If an operator does not take adequate corrective action within the required period, the market surveillance authority can take provisional measures to prohibit or restrict the AI system from being made available on the national market or put into service [1]. The authority may also decide to withdraw the product or the standalone AI system from the market or recall it [1]. Additionally, the authority must notify the Commission and other Member States of these measures without undue delay [1].

**Passages the answer cites**

- **[1] Art. 79(5)**

> AI Act › Article 79 › Procedure at national level for dealing with AI systems presenting a risk › paragraph 5
> Where the operator of an AI system does not take adequate corrective action within the period referred to in paragraph 2, the market surveillance authority shall take all appropriate provisional measures to prohibit or restrict the AI system’s being made available on its national market or put into service, to withdraw the product or the standalone AI system from that market or to recall it. That authority shall without undue delay notify the Commission and the other Member States of those measures.

**Provisions the golden set expects**

- **Art. 79(5)**

> AI Act › Article 79 › Procedure at national level for dealing with AI systems presenting a risk › paragraph 5
> Where the operator of an AI system does not take adequate corrective action within the period referred to in paragraph 2, the market surveillance authority shall take all appropriate provisional measures to prohibit or restrict the AI system’s being made available on its national market or put into service, to withdraw the product or the standalone AI system from that market or to recall it. That authority shall without undue delay notify the Commission and the other Member States of those measures.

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

Note: [sonnet] Art. 79(5) states exactly these measures (provisional measures, withdrawal, recall, notification to Commission and Member States), and the answer reproduces them.

---

## 5. qa-0005 (en, factual)

<!-- id: qa-0005 -->

**Question:** How long do members of the advisory forum serve in their roles?

**Answer:**

> The term of office for members of the advisory forum is two years [1]. This term may be extended for a maximum of four additional years [1].

**Passages the answer cites**

- **[1] Art. 67(4)**

> AI Act › Article 67 › Advisory forum › paragraph 4
> The term of office of the members of the advisory forum shall be two years, which may be extended by up to no more than four years.

**Provisions the golden set expects**

- **Art. 67(4)**

> AI Act › Article 67 › Advisory forum › paragraph 4
> The term of office of the members of the advisory forum shall be two years, which may be extended by up to no more than four years.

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

Note: [sonnet] Art. 67(4): term of two years, extendable by up to no more than four years; the answer matches.

---

## 6. qa-0030 (en, factual)

<!-- id: qa-0030 -->

**Question:** How will the AI Office monitor whether companies are actually following the rules set out in the codes of practice?

**Answer:**

> The AI Office may take necessary actions to monitor how providers of general-purpose AI models implement the Regulation and adhere to approved codes of practice [1]. To ensure this, the AI Office aims to have participants in these codes of practice report regularly on their implementation of commitments, the measures they have taken, and their outcomes [2]. These reports may include measurements against appropriate key performance indicators [2]. Note that recitals are not binding [3][4][8].

**Passages the answer cites**

- **[1] Art. 89(1)**

> AI Act › Article 89 › Monitoring actions › paragraph 1
> For the purpose of carrying out the tasks assigned to it under this Section, the AI Office may take the necessary actions to monitor the effective implementation and compliance with this Regulation by providers of general-purpose AI models, including their adherence to approved codes of practice.

- **[2] Art. 56(5)**

> AI Act › Article 56 › Codes of practice › paragraph 5
> The AI Office shall aim to ensure that participants to the codes of practice report regularly to the AI Office on the implementation of the commitments and the measures taken and their outcomes, including as measured against the key performance indicators as appropriate. Key performance indicators and reporting commitments shall reflect differences in size and capacity between various participants.

- **[3] Recital 162**

> AI Act › Recital 162
> To make best use of the centralised Union expertise and synergies at Union level, the powers of supervision and enforcement of the obligations on providers of general-purpose AI models should be a competence of the Commission. The AI Office should be able to carry out all necessary actions to monitor the effective implementation of this Regulation as regards general-purpose AI models. It should be able to investigate possible infringements of the rules on providers of general-purpose AI models both on its own initiative, following the results of its monitoring activities, or upon request from market surveillance authorities in line with the conditions set out in this Regulation. To support effective monitoring of the AI Office, it should provide for the possibility that downstream providers lodge complaints about possible infringements of the rules on providers of general-purpose AI models and systems.

- **[4] Recital 164**

> AI Act › Recital 164
> The AI Office should be able to take the necessary actions to monitor the effective implementation of and compliance with the obligations for providers of general-purpose AI models laid down in this Regulation. The AI Office should be able to investigate possible infringements in accordance with the powers provided for in this Regulation, including by requesting documentation and information, by conducting evaluations, as well as by requesting measures from providers of general-purpose AI models. When conducting evaluations, in order to make use of independent expertise, the AI Office should be able to involve independent experts to carry out the evaluations on its behalf. Compliance with the obligations should be enforceable, inter alia, through requests to take appropriate measures, including risk mitigation measures in the case of identified systemic risks as well as restricting the making available on the market, withdrawing or recalling the model. As a safeguard, where needed beyond the procedural rights provided for in this Regulation, providers of general-purpose AI models should have the procedural rights provided for in Article 18 of Regulation (EU) 2019/1020, which should apply mutatis mutandis, without prejudice to more specific procedural rights provided for by this Regulation.

- **[8] Recital 117**

> AI Act › Recital 117
> The codes of practice should represent a central tool for the proper compliance with the obligations provided for under this Regulation for providers of general-purpose AI models. Providers should be able to rely on codes of practice to demonstrate compliance with the obligations. By means of implementing acts, the Commission may decide to approve a code of practice and give it a general validity within the Union, or, alternatively, to provide common rules for the implementation of the relevant obligations, if, by the time this Regulation becomes applicable, a code of practice cannot be finalised or is not deemed adequate by the AI Office. Once a harmonised standard is published and assessed as suitable to cover the relevant obligations by the AI Office, compliance with a European harmonised standard should grant providers the presumption of conformity. Providers of general-purpose AI models should furthermore be able to demonstrate compliance using alternative adequate means, if codes of practice or harmonised standards are not available, or they choose not to rely on those.

**Provisions the golden set expects**

- **Art. 56(5)**

> AI Act › Article 56 › Codes of practice › paragraph 5
> The AI Office shall aim to ensure that participants to the codes of practice report regularly to the AI Office on the implementation of the commitments and the measures taken and their outcomes, including as measured against the key performance indicators as appropriate. Key performance indicators and reporting commitments shall reflect differences in size and capacity between various participants.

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

Note: [sonnet] Art. 56(5) (regular reporting with KPIs) and Art. 89(1) (AI Office monitoring of adherence to codes of practice) both answer directly; the answer uses both correctly, but the golden set lists only Art. 56(5)/(6). The closing recital remark is irrelevant but harmless.

---

## 7. qa-0013 (en, factual)

<!-- id: qa-0013 -->

**Question:** Where does the money from fines and penalty payments go?

**Answer:**

> Funds collected through the imposition of fines or periodic penalty payments under Article 75c shall contribute to the general budget of the Union [1]. Additionally, funds collected from fines imposed on Union institutions, bodies, offices, and agencies shall also contribute to the general budget of the Union [2].

**Passages the answer cites**

- **[1] Art. 75c(7)**

> AI Act › Article 75c › Non-compliance, fines and periodic penalty payments › paragraph 7
> Funds collected through the imposition of fines or periodic penalty payments pursuant to this Article shall contribute to the general budget of the Union.

- **[2] Art. 100(6)**

> AI Act › Article 100 › Administrative fines on Union institutions, bodies, offices and agencies › paragraph 6
> Funds collected by imposition of fines in this Article shall contribute to the general budget of the Union. The fines shall not affect the effective operation of the Union institution, body, office or agency fined.

**Provisions the golden set expects**

- **Art. 75c(7)**

> AI Act › Article 75c › Non-compliance, fines and periodic penalty payments › paragraph 7
> Funds collected through the imposition of fines or periodic penalty payments pursuant to this Article shall contribute to the general budget of the Union.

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

Note: [sonnet] Art. 75c(7) and Art. 100(6) both say fines contribute to the Union's general budget. The texts say nothing about where Member State fines under Art. 99 go, so the answer cannot be more complete.

---

## 8. qa-0108 (it, factual)

<!-- id: qa-0108 -->

**Question:** Come viene gestita la collaborazione tra le autorità nel caso in cui i nuovi sistemi di intelligenza artificiale coinvolgano l'uso di dati personali durante le fasi di sperimentazione?

**Answer:**

> Le autorità nazionali competenti devono garantire che le autorità per la protezione dei dati siano associate al funzionamento dello spazio di sperimentazione normativa per l'IA [1]. Queste autorità partecipano al controllo degli aspetti relativi al trattamento dei dati personali nei limiti dei loro rispettivi compiti e poteri [1][2]. Inoltre, le autorità nazionali competenti, il Garante europeo della protezione dei dati e l'ufficio per l'IA coordinano le loro attività e cooperano nell'ambito del comitato [4].

**Passages the answer cites**

- **[1] Art. 57, par. 10**

> AI Act › Articolo 57 › Spazi di sperimentazione normativa per l'IA › paragrafo 10
> Le autorità nazionali competenti garantiscono che, nella misura in cui i sistemi di IA innovativi comportano il trattamento di dati personali o rientrano altrimenti nell'ambito di competenza di altre autorità nazionali o autorità competenti che forniscono o sostengono l'accesso ai dati, le autorità competenti per la protezione dei dati e tali altre autorità nazionali o competenti siano associate al funzionamento dello spazio di sperimentazione normativa per l'IA e partecipino al controllo di tali aspetti nei limiti dei rispettivi compiti e poteri.

- **[2] Omnibus digitale sull'IA, considerando 25**

> Omnibus digitale sull'IA › Considerando 25
> È inoltre opportuno chiarire le disposizioni sulla cooperazione tra le pertinenti autorità competenti per la gestione di uno spazio di sperimentazione normativa per l'IA al fine di garantirne l'efficace funzionamento. Per tale ragione, i poteri conferiti alla Commissione di adottare atti di esecuzione che precisino le modalità dettagliate per l'istituzione, lo sviluppo, l'attuazione, il funzionamento e la supervisione degli spazi di sperimentazione normativa per l'IA dovrebbero essere estesi per comprendere anche aspetti relativi alla governance di tali spazi di sperimentazione normativa. Inoltre, quando gli spazi di sperimentazione normativa per l'IA comportano sistemi di IA innovativi che trattano dati personali o rientrano altrimenti nell'ambito di competenza di altre autorità nazionali o autorità competenti che forniscono o sostengono l'accesso ai dati, le pertinenti autorità di vigilanza competenti dovrebbero essere associate al funzionamento dello spazio di sperimentazione normativa per l'IA e partecipare al controllo di tali aspetti avvalendosi dei rispettivi compiti e poteri.

- **[4] Art. 57, par. 14**

> AI Act › Articolo 57 › Spazi di sperimentazione normativa per l'IA › paragrafo 14
> Le autorità nazionali competenti, il Garante europeo della protezione dei dati e l'ufficio per l'IA, se del caso e nell'ambito delle rispettive competenze, coordinano le loro attività e cooperano nel quadro del comitato. Essi possono sostenere l'istituzione e il funzionamento congiunti degli spazi di sperimentazione normativa per l'IA, anche in settori diversi, e scambiare le migliori pratiche in materia.

**Provisions the golden set expects**

- **Art. 57, par. 10**

> AI Act › Articolo 57 › Spazi di sperimentazione normativa per l'IA › paragrafo 10
> Le autorità nazionali competenti garantiscono che, nella misura in cui i sistemi di IA innovativi comportano il trattamento di dati personali o rientrano altrimenti nell'ambito di competenza di altre autorità nazionali o autorità competenti che forniscono o sostengono l'accesso ai dati, le autorità competenti per la protezione dei dati e tali altre autorità nazionali o competenti siano associate al funzionamento dello spazio di sperimentazione normativa per l'IA e partecipino al controllo di tali aspetti nei limiti dei rispettivi compiti e poteri.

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

Note: [sonnet] Art. 57(10) (data protection authorities associated with and participating in the sandbox) and Art. 57(14) (cooperation via the Board) answer it, and the answer reproduces them. The Omnibus recital is only supporting.

---

## 9. qa-0175 (it, factual)

<!-- id: qa-0175 -->

**Question:** Quali sono gli obblighi principali che la nostra azienda deve rispettare se sviluppiamo un sistema di intelligenza artificiale ad alto rischio?

**Answer:**

> In qualità di fornitori di sistemi di IA ad alto rischio, dovete garantire che il sistema sia sottoposto alla pertinente procedura di valutazione della conformità prima di essere immesso sul mercato o messo in servizio [4]. I sistemi devono essere progettati e sviluppati in modo da garantire un funzionamento sufficientemente trasparente, permettendo ai deployer di interpretare l'output e utilizzarlo correttamente [8]. Inoltre, dovete redigere la documentazione tecnica e nominare un rappresentante autorizzato [7]. Secondo quanto indicato nei considerando (che non sono vincolanti), i sistemi dovrebbero essere progettati per consentire la sorveglianza umana e il fornitore dovrebbe individuare misure adeguate a tale scopo prima dell'immissione sul mercato [6].

**Passages the answer cites**

- **[4] Art. 16, lett. f)**

> AI Act › Articolo 16 › Obblighi dei fornitori dei sistemi di IA ad alto rischio › lettera f)
> I fornitori dei sistemi di IA ad alto rischio:
> garantiscono che il sistema di IA ad alto rischio sia sottoposto alla pertinente procedura di valutazione della conformità di cui all'articolo 43 prima che sia immesso sul mercato o messo in servizio;

- **[6] Considerando 73**

> AI Act › Considerando 73
> I sistemi di IA ad alto rischio dovrebbero essere progettati e sviluppati in modo da consentire alle persone fisiche di sorvegliarne il funzionamento, garantire che siano utilizzati come previsto e che i loro impatti siano affrontati durante il ciclo di vita del sistema.
> Il fornitore del sistema dovrebbe a tal fine individuare misure di sorveglianza umana adeguate prima dell'immissione del sistema sul mercato o della sua messa in servizio.
> Tali misure dovrebbero in particolare garantire, ove opportuno, che il sistema sia soggetto a vincoli operativi intrinseci che il sistema stesso non può annullare e che risponda all'operatore umano, e che le persone fisiche alle quali è stata affidata la sorveglianza umana dispongano delle competenze, della formazione e dell'autorità necessarie per svolgere tale ruolo.
> È inoltre essenziale, se del caso, garantire che i sistemi di IA ad alto rischio includano meccanismi per guidare e informare la persona fisica alla quale è stata affidata la sorveglianza umana affinché prenda decisioni informate in merito alla possibilità, ai tempi e alle modalità di intervento, onde evitare conseguenze negative o rischi, oppure affinché arresti il sistema, qualora non funzionasse come previsto.
> Tenuto conto delle conseguenze significative per le persone in caso di una corrispondenza non corretta da parte di determinati sistemi di identificazione biometrica, è opportuno prevedere un requisito rafforzato di sorveglianza umana per tali sistemi, in modo che il deployer non possa adottare alcuna azione o decisione sulla base dell'identificazione risultante dal sistema, a meno che ciò non sia stato verificato e confermato separatamente da almeno due persone fisiche.
> Tali persone potrebbero provenire da una o più entità e comprendere la persona che gestisce o utilizza il sistema.
> Tale requisito non dovrebbe comportare oneri o ritardi inutili e potrebbe essere sufficiente che le verifiche separate da parte delle diverse persone siano automaticamente registrate nei log generati dal sistema.
> Date le specificità dei settori delle attività di contrasto, della migrazione, del controllo delle frontiere e dell'asilo, tale requisito non dovrebbe applicarsi se il diritto dell'Unione o nazionale ritenga sproporzionata la sua applicazione.

- **[7] Art. 23, par. 1**

> AI Act › Articolo 23 › Obblighi degli importatori › paragrafo 1
> Prima di immettere sul mercato un sistema di IA ad alto rischio, gli importatori garantiscono che il sistema sia conforme al presente regolamento verificando che:
> a) il fornitore di tale sistema di IA ad alto rischio abbia eseguito la pertinente procedura di valutazione della conformità di cui all'articolo 43;
> b) il fornitore abbia redatto la documentazione tecnica conformemente all'articolo 11 e all'allegato IV;
> c) il sistema rechi la necessaria marcatura CE e sia accompagnato dalla dichiarazione di conformità UE di cui all’articolo 47 e dalle istruzioni per l'uso;
> d) il fornitore abbia nominato un rappresentante autorizzato conformemente all'articolo 22, paragrafo 1.

- **[8] Art. 13, par. 1**

> AI Act › Articolo 13 › Trasparenza e fornitura di informazioni ai deployer › paragrafo 1
> I sistemi di IA ad alto rischio sono progettati e sviluppati in modo tale da garantire che il loro funzionamento sia sufficientemente trasparente da consentire ai deployer di interpretare l'output del sistema e utilizzarlo adeguatamente. Sono garantiti un tipo e un livello di trasparenza adeguati, che consentano di conseguire il rispetto dei pertinenti obblighi del fornitore e del deployer di cui alla sezione 3.

**Provisions the golden set expects**

- **Art. 16**

> I fornitori dei sistemi di IA ad alto rischio:
> garantiscono che i loro sistemi di IA ad alto rischio siano conformi ai requisiti di cui alla sezione 2;
> indicano sul sistema di IA ad alto rischio oppure, ove ciò non sia possibile, sul suo imballaggio o sui documenti di accompagnamento, a seconda dei casi, il loro nome, la loro denominazione commerciale registrata o il loro marchio registrato e l'indirizzo al quale possono essere contattati;
> dispongono di un sistema di gestione della qualità conforme all'articolo 17;
> conservano la documentazione di cui all'articolo 18;
> quando sono sotto il loro controllo, conservano i log generati automaticamente dai loro sistemi di IA ad alto rischio di cui all'articolo 19;
> garantiscono che il sistema di IA ad alto rischio sia sottoposto alla pertinente procedura di valutazione della conformità di cui all'articolo 43 prima che sia immesso sul mercato o messo in servizio;
> elaborano una dichiarazione di conformità UE a norma dell'articolo 47;
> appongono la marcatura CE sul sistema di IA ad alto rischio oppure, ove ciò non sia possibile, sul suo imballaggio o sui documenti di accompagnamento per indicare la conformità al presente regolamento a norma dell'articolo 48;
> rispettano gli obblighi di registrazione di cui all'articolo 49, paragrafo 1;
> adottano le necessarie misure correttive e forniscono le informazioni necessarie in conformità dell'articolo 20;
> su richiesta motivata di un'autorità nazionale competente, dimostrano la conformità del sistema di IA ad alto rischio ai requisiti di cui alla sezione 2;
> garantiscono che il sistema di IA ad alto rischio sia conforme ai requisiti di accessibilità in conformità delle direttive (UE) 2016/2102 e (UE) 2019/882.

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

Note: [sonnet] Art. 23(1) is an importer obligation, yet it is cited as a provider duty, and appointing an authorised representative applies only to third-country providers (Art. 22(1)), not unconditionally. The answer also leaves out most of the Art. 16 list (quality management system, logs, CE marking, registration and so on). Unsupported: dovete redigere la documentazione tecnica e nominare un rappresentante autorizzato [7] — [7] is Art. 23(1), an obligation of importers to verify that the provider drew up the technical documentation and appointed an authorised representative; it is not stated there as a direct obligation of the provider.

---

## 10. qa-0128 (it, multi_hop)

<!-- id: qa-0128 -->

**Question:** Possiamo testare i nostri sistemi di intelligenza artificiale ad alto rischio in condizioni reali prima di venderli o metterli in funzione?

**Answer:**

> Sì, i fornitori o i potenziali fornitori possono effettuare prove dei sistemi di IA ad alto rischio in condizioni reali in qualsiasi momento prima della loro immissione sul mercato o della messa in servizio [1]. Queste prove possono essere condotte da soli o in collaborazione con uno o più deployer [1]. Le prove devono essere effettuate sulla base di metriche e soglie probabilistiche definite in precedenza e adeguate alla finalità del sistema [6]. Inoltre, le prove non devono durare più di quanto necessario per raggiungere gli obiettivi e, in ogni caso, non possono superare i sei mesi, salvo una possibile proroga di altri sei mesi [8].

**Passages the answer cites**

- **[1] Art. 60, par. 2**

> AI Act › Articolo 60 › Prove di sistemi di IA ad alto rischio in condizioni reali al di fuori degli spazi di sperimentazione normativa per l'IA › paragrafo 2
> I fornitori o potenziali fornitori possono effettuare prove dei sistemi di IA ad alto rischio di cui all'allegato III o disciplinati dalla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, in condizioni reali in qualsiasi momento prima dell'immissione sul mercato o della messa in servizio del sistema di IA ad alto rischio, da soli o in partenariato con uno o più deployer o potenziali deployer.

- **[6] Art. 9, par. 8**

> AI Act › Articolo 9 › Sistema di gestione dei rischi › paragrafo 8
> Le prove dei sistemi di IA ad alto rischio sono effettuate, a seconda dei casi, in un qualsiasi momento dell'intero processo di sviluppo e, in ogni caso, prima della loro immissione sul mercato o messa in servizio. Le prove sono effettuate sulla base di metriche e soglie probabilistiche definite precedentemente e adeguate alla finalità prevista perseguita dal sistema di IA ad alto rischio.

- **[8] Art. 60, par. 4, lett. f)**

> AI Act › Articolo 60 › Prove di sistemi di IA ad alto rischio in condizioni reali al di fuori degli spazi di sperimentazione normativa per l'IA › paragrafo 4 › lettera f)
> I fornitori o potenziali fornitori possono effettuare le prove in condizioni reali solo se sono soddisfatte tutte le condizioni seguenti:
> le prove in condizioni reali non durano più di quanto necessario per conseguire i rispettivi obiettivi e, in ogni caso, non più di sei mesi, che possono essere prorogati per un ulteriore periodo di sei mesi, previa notifica da parte del fornitore o del potenziale fornitore all’autorità di vigilanza del mercato, corredata della motivazione relativa alla necessità di tale proroga;

**Provisions the golden set expects**

- **Art. 60, par. 2**

> AI Act › Articolo 60 › Prove di sistemi di IA ad alto rischio in condizioni reali al di fuori degli spazi di sperimentazione normativa per l'IA › paragrafo 2
> I fornitori o potenziali fornitori possono effettuare prove dei sistemi di IA ad alto rischio di cui all'allegato III o disciplinati dalla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, in condizioni reali in qualsiasi momento prima dell'immissione sul mercato o della messa in servizio del sistema di IA ad alto rischio, da soli o in partenariato con uno o più deployer o potenziali deployer.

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

Note: [opus] Art. 60(2) supports the 'yes', but the answer omits that it covers only Annex III / Annex I Section A systems and that testing is allowed only if all the Art. 60(4) conditions are met (plan, authority approval, registration, consent...). Applying Art. 9(8) to real-world testing is backed, since Art. 9(7) makes real-world testing part of the testing procedures, and dropping the notification condition of Art. 60(4)(f) is an omission, not an addition.

---

## 11. qa-0031 (en, factual)

<!-- id: qa-0031 -->

**Question:** Under what circumstances can the scientific panel notify the AI Office about a general-purpose AI model?

**Answer:**

> The scientific panel may provide a qualified alert to the AI Office if it suspects that a general-purpose AI model poses a concrete identifiable risk at the Union level [1]. Additionally, the panel can issue an alert if it suspects that a general-purpose AI model meets the specific conditions referred to in Article 51 [1]. These alerts are intended to support the monitoring activities of the AI Office and may trigger follow-up actions, such as investigations [2]. Note that Recital 163 is not binding [2].

**Passages the answer cites**

- **[1] Art. 90(1)**

> AI Act › Article 90 › Alerts of systemic risks by the scientific panel › paragraph 1
> The scientific panel may provide a qualified alert to the AI Office where it has reason to suspect that:
> (a) a general-purpose AI model poses concrete identifiable risk at Union level; or
> (b) a general-purpose AI model meets the conditions referred to in Article 51.

- **[2] Recital 163**

> AI Act › Recital 163
> With a view to complementing the governance systems for general-purpose AI models, the scientific panel should support the monitoring activities of the AI Office and may, in certain cases, provide qualified alerts to the AI Office which trigger follow-ups, such as investigations. This should be the case where the scientific panel has reason to suspect that a general-purpose AI model poses a concrete and identifiable risk at Union level. Furthermore, this should be the case where the scientific panel has reason to suspect that a general-purpose AI model meets the criteria that would lead to a classification as general-purpose AI model with systemic risk. To equip the scientific panel with the information necessary for the performance of those tasks, there should be a mechanism whereby the scientific panel can request the Commission to require documentation or information from a provider.

**Provisions the golden set expects**

- **Art. 90(1)**

> AI Act › Article 90 › Alerts of systemic risks by the scientific panel › paragraph 1
> The scientific panel may provide a qualified alert to the AI Office where it has reason to suspect that:
> (a) a general-purpose AI model poses concrete identifiable risk at Union level; or
> (b) a general-purpose AI model meets the conditions referred to in Article 51.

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

Note: [sonnet] Art. 90(1) lists exactly the two grounds (concrete identifiable Union-level risk; meeting Art. 51 conditions); Recital 163 adds only the follow-up context.

---

## 12. qa-0116 (it, factual)

<!-- id: qa-0116 -->

**Question:** Cosa deve fare un importatore se un'autorità nazionale richiede prove che un sistema di IA ad alto rischio sia a norma?

**Answer:**

> L'importatore deve fornire all'autorità competente tutte le informazioni e la documentazione necessarie per dimostrare che il sistema di IA ad alto rischio rispetti i requisiti previsti [1]. Tale documentazione deve essere fornita in una lingua che l'autorità nazionale possa comprendere facilmente [1]. Inoltre, l'importatore deve garantire che la documentazione tecnica sia messa a disposizione dell'autorità stessa [1].

**Passages the answer cites**

- **[1] Art. 23, par. 6**

> AI Act › Articolo 23 › Obblighi degli importatori › paragrafo 6
> Gli importatori forniscono alla pertinente autorità competente, su richiesta motivata, tutte le informazioni e la documentazione, comprese quelle di cui al paragrafo 5, necessarie per dimostrare la conformità di un sistema di IA ad alto rischio ai requisiti di cui alla sezione 2 in una lingua che può essere compresa facilmente da tale autorità nazionale competente. A tal fine garantiscono altresì che la documentazione tecnica possa essere messa a disposizione di tale autorità.

**Provisions the golden set expects**

- **Art. 23, par. 6**

> AI Act › Articolo 23 › Obblighi degli importatori › paragrafo 6
> Gli importatori forniscono alla pertinente autorità competente, su richiesta motivata, tutte le informazioni e la documentazione, comprese quelle di cui al paragrafo 5, necessarie per dimostrare la conformità di un sistema di IA ad alto rischio ai requisiti di cui alla sezione 2 in una lingua che può essere compresa facilmente da tale autorità nazionale competente. A tal fine garantiscono altresì che la documentazione tecnica possa essere messa a disposizione di tale autorità.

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

Note: [sonnet] Art. 23(6) is restated faithfully: information and documentation on request, in a language the authority understands, technical documentation made available.

---

## 13. qa-0038 (en, factual)

<!-- id: qa-0038 -->

**Question:** If our company uses a high-risk AI system to make decisions that significantly impact someone's legal rights or well-being, what information must we provide to them?

**Answer:**

> If a deployer makes a decision based mainly on the output from certain high-risk AI systems listed in Annex III (excluding those under point 2) that produces legal effects or significantly affects a person's health, safety, or fundamental rights, that person has the right to receive clear and meaningful explanations [3]. These explanations must cover the role of the AI system in the decision-making procedure and the main elements of the decision taken [3]. Additionally, when making or assisting in decisions related to natural persons, deployers of certain high-risk AI systems should inform those persons they are subject to the system, including its intended purpose and the type of decisions it makes [1]. They must also inform the individuals about their right to an explanation provided under this Regulation [1]. Note that Recitals 93 and 171 are not binding [1][2].

**Passages the answer cites**

- **[1] Recital 93**

> AI Act › Recital 93
> Whilst risks related to AI systems can result from the way such systems are designed, risks can as well stem from how such AI systems are used. Deployers of high-risk AI system therefore play a critical role in ensuring that fundamental rights are protected, complementing the obligations of the provider when developing the AI system. Deployers are best placed to understand how the high-risk AI system will be used concretely and can therefore identify potential significant risks that were not foreseen in the development phase, due to a more precise knowledge of the context of use, the persons or groups of persons likely to be affected, including vulnerable groups. Deployers of high-risk AI systems listed in an annex to this Regulation also play a critical role in informing natural persons and should, when they make decisions or assist in making decisions related to natural persons, where applicable, inform the natural persons that they are subject to the use of the high-risk AI system. This information should include the intended purpose and the type of decisions it makes. The deployer should also inform the natural persons about their right to an explanation provided under this Regulation. With regard to high-risk AI systems used for law enforcement purposes, that obligation should be implemented in accordance with Article 13 of Directive (EU) 2016/680.

- **[2] Recital 171**

> AI Act › Recital 171
> Affected persons should have the right to obtain an explanation where a deployer’s decision is based mainly upon the output from certain high-risk AI systems that fall within the scope of this Regulation and where that decision produces legal effects or similarly significantly affects those persons in a way that they consider to have an adverse impact on their health, safety or fundamental rights. That explanation should be clear and meaningful and should provide a basis on which the affected persons are able to exercise their rights. The right to obtain an explanation should not apply to the use of AI systems for which exceptions or restrictions follow from Union or national law and should apply only to the extent this right is not already provided for under Union law.

- **[3] Art. 86(1)**

> AI Act › Article 86 › Right to explanation of individual decision-making › paragraph 1
> Any affected person subject to a decision which is taken by the deployer on the basis of the output from a high-risk AI system listed in Annex III, with the exception of systems listed under point 2 thereof, and which produces legal effects or similarly significantly affects that person in a way that they consider to have an adverse impact on their health, safety or fundamental rights shall have the right to obtain from the deployer clear and meaningful explanations of the role of the AI system in the decision-making procedure and the main elements of the decision taken.

**Provisions the golden set expects**

- **Art. 86(1)**

> AI Act › Article 86 › Right to explanation of individual decision-making › paragraph 1
> Any affected person subject to a decision which is taken by the deployer on the basis of the output from a high-risk AI system listed in Annex III, with the exception of systems listed under point 2 thereof, and which produces legal effects or similarly significantly affects that person in a way that they consider to have an adverse impact on their health, safety or fundamental rights shall have the right to obtain from the deployer clear and meaningful explanations of the role of the AI system in the decision-making procedure and the main elements of the decision taken.

**Is the answer right?**

- [ ] correct and complete
- [x] correct but incomplete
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

Note: [opus] Art. 86(1) [3] says 'on the basis of the output'; the qualifier 'mainly' comes from Recital 171 and is wrongly attributed to [3]. The duty to inform persons that they are subject to the system is binding under Art. 26(11), but the answer gives it only as recital guidance ('should').

---

## 14. qa-0112 (it, factual)

<!-- id: qa-0112 -->

**Question:** Chi si occupa di gestire e controllare gli enti che devono certificare la conformità dei prodotti?

**Answer:**

> Ogni Stato membro deve designare o istituire almeno un'autorità di notifica [3]. Questa autorità è responsabile della predisposizione e dell'esecuzione delle procedure necessarie per la valutazione, la designazione, la notifica e il monitoraggio degli organismi di valutazione della conformità [3]. Tali procedure vengono sviluppate attraverso la collaborazione tra le autorità di notifica di tutti gli Stati membri [3].

**Passages the answer cites**

- **[3] Art. 28, par. 1**

> AI Act › Articolo 28 › Autorità di notifica › paragrafo 1
> Ciascuno Stato membro designa o istituisce almeno un'autorità di notifica responsabile della predisposizione e dell'esecuzione delle procedure necessarie per la valutazione, la designazione e la notifica degli organismi di valutazione della conformità e per il loro monitoraggio. Tali procedure sono sviluppate nell'ambito della collaborazione tra le autorità di notifica di tutti gli Stati membri.

**Provisions the golden set expects**

- **Art. 28, par. 1**

> AI Act › Articolo 28 › Autorità di notifica › paragrafo 1
> Ciascuno Stato membro designa o istituisce almeno un'autorità di notifica responsabile della predisposizione e dell'esecuzione delle procedure necessarie per la valutazione, la designazione e la notifica degli organismi di valutazione della conformità e per il loro monitoraggio. Tali procedure sono sviluppate nell'ambito della collaborazione tra le autorità di notifica di tutti gli Stati membri.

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

Note: [sonnet] Art. 28(1) (notifying authority) answers the question; the answer paraphrases it accurately. Art. 28(2) (accreditation body alternative) is a minor addition.

---

## 15. qa-0110 (it, factual)

<!-- id: qa-0110 -->

**Question:** Cosa dobbiamo considerare quando gestiamo i rischi legati a un sistema di intelligenza artificiale ad alto rischio?

**Answer:**

> Per gestire i rischi di un sistema di IA ad alto rischio, occorre adottare misure che eliminino o riducano i pericoli individuati attraverso un'adeguata progettazione e fabbricazione, oppure attuare misure di attenuazione e controllo per i rischi che non possono essere eliminati [1]. È necessario che i rischi residui, sia quelli associati a ciascun pericolo che il rischio residuo complessivo, siano considerati accettabili [1]. Nella scelta delle misure più appropriate, si devono tenere in considerazione le conoscenze tecniche, l'esperienza, l'istruzione e la formazione del deployer, oltre al contesto in cui il sistema è destinato a essere usato [1]. Il processo di gestione deve essere un ciclo continuo che include l'identificazione e l'analisi dei rischi noti e ragionevolmente prevedibili per la salute, la sicurezza e i diritti fondamentali [4]. Inoltre, bisogna valutare i rischi che possono emergere dall'uso improprio ragionevolmente prevedibile e quelli derivanti dai dati raccolti dal monitoraggio successivo all'immissione sul mercato [4].

**Passages the answer cites**

- **[1] Art. 9, par. 5**

> AI Act › Articolo 9 › Sistema di gestione dei rischi › paragrafo 5
> Le misure di gestione dei rischi di cui al paragrafo 2, lettera d), sono tali che i pertinenti rischi residui associati a ciascun pericolo nonché il rischio residuo complessivo dei sistemi di IA ad alto rischio sono considerati accettabili.
> Nell'individuare le misure di gestione dei rischi più appropriate, occorre garantire quanto segue:
> a) l'eliminazione o la riduzione dei rischi individuati e valutati a norma del paragrafo 2, per quanto possibile dal punto di vista tecnico attraverso un'adeguata progettazione e fabbricazione del sistema di IA ad alto rischio;
> b) ove opportuno, l'attuazione di adeguate misure di attenuazione e di controllo nell'affrontare i rischi che non possono essere eliminati;
> c) la fornitura delle informazioni richieste a norma dell'articolo 13 e, ove opportuno, la formazione dei deployer.
> Al fine di eliminare o ridurre i rischi connessi all'uso del sistema di IA ad alto rischio, si tengono debitamente in considerazione le conoscenze tecniche, l'esperienza, l'istruzione e la formazione che ci si può aspettare dal deployer e il contesto presumibile in cui il sistema è destinato ad essere usato.

- **[4] Art. 9, par. 2**

> AI Act › Articolo 9 › Sistema di gestione dei rischi › paragrafo 2
> Il sistema di gestione dei rischi è inteso come un processo iterativo continuo pianificato ed eseguito nel corso dell'intero ciclo di vita di un sistema di IA ad alto rischio, che richiede un riesame e un aggiornamento costanti e sistematici. Esso comprende le fasi seguenti:
> a) identificazione e analisi dei rischi noti e ragionevolmente prevedibili che il sistema di IA ad alto rischio può porre per la salute, la sicurezza e i diritti fondamentali quando il sistema di IA ad alto rischio è utilizzato conformemente alla sua finalità prevista;
> b) stima e valutazione dei rischi che possono emergere quando il sistema di IA ad alto rischio è usato conformemente alla sua finalità prevista e in condizioni di uso improprio ragionevolmente prevedibile;
> c) valutazione di altri eventuali rischi derivanti dall'analisi dei dati raccolti dal sistema di monitoraggio successivo all'immissione sul mercato di cui all'articolo 72;
> d) adozione di misure di gestione dei rischi opportune e mirate intese ad affrontare i rischi individuati ai sensi della lettera a).

**Provisions the golden set expects**

- **Art. 9, par. 2**

> AI Act › Articolo 9 › Sistema di gestione dei rischi › paragrafo 2
> Il sistema di gestione dei rischi è inteso come un processo iterativo continuo pianificato ed eseguito nel corso dell'intero ciclo di vita di un sistema di IA ad alto rischio, che richiede un riesame e un aggiornamento costanti e sistematici. Esso comprende le fasi seguenti:
> a) identificazione e analisi dei rischi noti e ragionevolmente prevedibili che il sistema di IA ad alto rischio può porre per la salute, la sicurezza e i diritti fondamentali quando il sistema di IA ad alto rischio è utilizzato conformemente alla sua finalità prevista;
> b) stima e valutazione dei rischi che possono emergere quando il sistema di IA ad alto rischio è usato conformemente alla sua finalità prevista e in condizioni di uso improprio ragionevolmente prevedibile;
> c) valutazione di altri eventuali rischi derivanti dall'analisi dei dati raccolti dal sistema di monitoraggio successivo all'immissione sul mercato di cui all'articolo 72;
> d) adozione di misure di gestione dei rischi opportune e mirate intese ad affrontare i rischi individuati ai sensi della lettera a).

- **Art. 9, par. 9**

> AI Act › Articolo 9 › Sistema di gestione dei rischi › paragrafo 9
> Nell'attuare il sistema di gestione dei rischi di cui ai paragrafi da 1 a 7, i fornitori prestano attenzione, nell'ottica della sua finalità prevista, all'eventualità che il sistema di IA ad alto rischio possa avere un impatto negativo sulle persone di età inferiore a 18 anni o, a seconda dei casi, su altri gruppi vulnerabili.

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

Note: [opus] The statements correctly map to Art. 9(5) and 9(2), with paraphrase only, but the answer leaves out Art. 9(9), which says what providers must consider: the impact on minors and vulnerable groups. Art. 9(9) is an expected provision and the question asks exactly what to consider.

---

## 16. qa-0173 (it, factual)

<!-- id: qa-0173 -->

**Question:** Come possono essere effettuate delle prove in contesti reali per i nostri sistemi di intelligenza artificiale ad alto rischio?

**Answer:**

> I fornitori o potenziali fornitori di sistemi di IA ad alto rischio possono effettuare prove in condizioni reali, rispettando i divieti previsti dall'articolo 5 e seguendo un piano di prova specifico [2]. Per procedere, è necessario che il fornitore abbia elaborato un piano di prova e lo abbia presentato all'autorità di vigilanza del mercato dello Stato membro interessato [4]. Tale autorità deve approvare sia le prove che il piano, a meno che non si applichi il principio dell'approvazione tacita previsto dal diritto nazionale [7]. Inoltre, le prove devono essere supervisionate da persone qualificate e dotate di autorità necessaria [3], e le decisioni del sistema devono poter essere efficacemente ribaltate o ignorate [1]. Infine, i soggetti coinvolti devono aver fornito il proprio consenso informato [5].

**Passages the answer cites**

- **[1] Art. 60, par. 4, lett. k)**

> AI Act › Articolo 60 › Prove di sistemi di IA ad alto rischio in condizioni reali al di fuori degli spazi di sperimentazione normativa per l'IA › paragrafo 4 › lettera k)
> I fornitori o potenziali fornitori possono effettuare le prove in condizioni reali solo se sono soddisfatte tutte le condizioni seguenti:
> le previsioni, le raccomandazioni o le decisioni del sistema di IA possono essere efficacemente ribaltate e ignorate.

- **[2] Art. 60, par. 1**

> AI Act › Articolo 60 › Prove di sistemi di IA ad alto rischio in condizioni reali al di fuori degli spazi di sperimentazione normativa per l'IA › paragrafo 1
> Le prove di sistemi di IA ad alto rischio in condizioni reali al di fuori degli spazi di sperimentazione normativa per l'IA possono essere effettuate da fornitori o potenziali fornitori di sistemi di IA ad alto rischio elencati nell'allegato III o disciplinati dalla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, conformemente al presente articolo e al piano di prova in condizioni reali di cui al presente articolo, fatti salvi i divieti di cui all'articolo 5.
> La Commissione, per mezzo di atti di esecuzione, specifica nel dettaglio gli elementi del piano di prova in condizioni reali. Tali atti di esecuzione sono adottati secondo la procedura d'esame di cui all'articolo 98, paragrafo 2.
> Il presente paragrafo lascia impregiudicato il diritto dell'Unione o nazionale concernente le prove in condizioni reali di sistemi di IA ad alto rischio relativi a prodotti disciplinati dalla normativa di armonizzazione dell'Unione elencata nell'allegato I.

- **[3] Art. 60, par. 4, lett. j)**

> AI Act › Articolo 60 › Prove di sistemi di IA ad alto rischio in condizioni reali al di fuori degli spazi di sperimentazione normativa per l'IA › paragrafo 4 › lettera j)
> I fornitori o potenziali fornitori possono effettuare le prove in condizioni reali solo se sono soddisfatte tutte le condizioni seguenti:
> le prove in condizioni reali sono efficacemente supervisionate dal fornitore o potenziale fornitore, nonché dai deployer o dai potenziali deployer, tramite persone adeguatamente qualificate nel settore pertinente e dotate delle capacità, della formazione e dell'autorità necessarie per svolgere i loro compiti;

- **[4] Art. 60, par. 4, lett. a)**

> AI Act › Articolo 60 › Prove di sistemi di IA ad alto rischio in condizioni reali al di fuori degli spazi di sperimentazione normativa per l'IA › paragrafo 4 › lettera a)
> I fornitori o potenziali fornitori possono effettuare le prove in condizioni reali solo se sono soddisfatte tutte le condizioni seguenti:
> il fornitore o potenziale fornitore ha elaborato un piano di prova in condizioni reali e lo ha presentato all'autorità di vigilanza del mercato dello Stato membro in cui devono essere effettuate le prove in condizioni reali;

- **[5] Art. 60, par. 4, lett. i)**

> AI Act › Articolo 60 › Prove di sistemi di IA ad alto rischio in condizioni reali al di fuori degli spazi di sperimentazione normativa per l'IA › paragrafo 4 › lettera i)
> I fornitori o potenziali fornitori possono effettuare le prove in condizioni reali solo se sono soddisfatte tutte le condizioni seguenti:
> i soggetti delle prove in condizioni reali hanno dato il proprio consenso informato a norma dell'articolo 61 o, nel caso delle attività di contrasto, qualora la richiesta di consenso informato impedisca di sottoporre a prova il sistema di IA, le prove stesse e i risultati delle prove in condizioni reali non hanno alcun effetto negativo sui soggetti e i loro dati personali sono cancellati dopo lo svolgimento della prova;

- **[7] Art. 60, par. 4, lett. b)**

> AI Act › Articolo 60 › Prove di sistemi di IA ad alto rischio in condizioni reali al di fuori degli spazi di sperimentazione normativa per l'IA › paragrafo 4 › lettera b)
> I fornitori o potenziali fornitori possono effettuare le prove in condizioni reali solo se sono soddisfatte tutte le condizioni seguenti:
> l'autorità nazionale di vigilanza del mercato dello Stato membro in cui devono essere effettuate le prove in condizioni reali ha approvato le prove in condizioni reali e il piano di prova in condizioni reali; se l'autorità di vigilanza del mercato non ha fornito una risposta entro 30 giorni, le prove in condizioni reali e il piano di prova in condizioni reali sono da intendersi approvati; se il diritto nazionale non prevede un'approvazione tacita, le prove in condizioni reali restano soggette ad autorizzazione;

**Provisions the golden set expects**

- **Art. 60, par. 1**

> AI Act › Articolo 60 › Prove di sistemi di IA ad alto rischio in condizioni reali al di fuori degli spazi di sperimentazione normativa per l'IA › paragrafo 1
> Le prove di sistemi di IA ad alto rischio in condizioni reali al di fuori degli spazi di sperimentazione normativa per l'IA possono essere effettuate da fornitori o potenziali fornitori di sistemi di IA ad alto rischio elencati nell'allegato III o disciplinati dalla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, conformemente al presente articolo e al piano di prova in condizioni reali di cui al presente articolo, fatti salvi i divieti di cui all'articolo 5.
> La Commissione, per mezzo di atti di esecuzione, specifica nel dettaglio gli elementi del piano di prova in condizioni reali. Tali atti di esecuzione sono adottati secondo la procedura d'esame di cui all'articolo 98, paragrafo 2.
> Il presente paragrafo lascia impregiudicato il diritto dell'Unione o nazionale concernente le prove in condizioni reali di sistemi di IA ad alto rischio relativi a prodotti disciplinati dalla normativa di armonizzazione dell'Unione elencata nell'allegato I.

**Is the answer right?**

- [ ] correct and complete
- [x] correct but incomplete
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

Note: [opus] Art. 60(4)(b) makes the AI Act's own 30-day tacit approval the default, with authorisation only where national law has no tacit approval; the answer reverses this into 'approval unless national-law tacit approval applies' and drops the 30 days. It also omits other Art. 60(4) conditions (registration, duration, vulnerable groups, deployer agreement). Art. 60(4) is already acceptable, so the golden set is right.

---

## 17. qa-0088 (en, factual)

<!-- id: qa-0088 -->

**Question:** Are there any AI systems that are banned because they use deceptive methods to influence people's behavior?

**Answer:**

> Yes, certain AI practices are prohibited [2]. Specifically, it is banned to place on the market, put into service, or use an AI system that employs subliminal techniques beyond a person's consciousness or purposefully manipulative or deceptive techniques [2]. This prohibition applies if these techniques have the objective or effect of materially distorting a person's or group's behavior by appreciably impairing their ability to make an informed decision, thereby causing or being likely to cause significant harm [2]. Additionally, non-binding recitals note that such systems may use stimuli beyond human perception or other techniques that subvert autonomy in ways people are not consciously aware of [1].

**Passages the answer cites**

- **[1] Recital 29**

> AI Act › Recital 29
> AI-enabled manipulative techniques can be used to persuade persons to engage in unwanted behaviours, or to deceive them by nudging them into decisions in a way that subverts and impairs their autonomy, decision-making and free choices.
> The placing on the market, the putting into service or the use of certain AI systems with the objective to or the effect of materially distorting human behaviour, whereby significant harms, in particular having sufficiently important adverse impacts on physical, psychological health or financial interests are likely to occur, are particularly dangerous and should therefore be prohibited.
> Such AI systems deploy subliminal components such as audio, image, video stimuli that persons cannot perceive, as those stimuli are beyond human perception, or other manipulative or deceptive techniques that subvert or impair person’s autonomy, decision-making or free choice in ways that people are not consciously aware of those techniques or, where they are aware of them, can still be deceived or are not able to control or resist them.
> This could be facilitated, for example, by machine-brain interfaces or virtual reality as they allow for a higher degree of control of what stimuli are presented to persons, insofar as they may materially distort their behaviour in a significantly harmful manner.
> In addition, AI systems may also otherwise exploit the vulnerabilities of a person or a specific group of persons due to their age, disability within the meaning of Directive (EU) 2019/882 of the European Parliament and of the Council , or a specific social or economic situation that is likely to make those persons more vulnerable to exploitation such as persons living in extreme poverty, ethnic or religious minorities.
> Such AI systems can be placed on the market, put into service or used with the objective to or the effect of materially distorting the behaviour of a person and in a manner that causes or is reasonably likely to cause significant harm to that or another person or groups of persons, including harms that may be accumulated over time and should therefore be prohibited.
> It may not be possible to assume that there is an intention to distort behaviour where the distortion results from factors external to the AI system which are outside the control of the provider or the deployer, namely factors that may not be reasonably foreseeable and therefore not possible for the provider or the deployer of the AI system to mitigate.
> In any case, it is not necessary for the provider or the deployer to have the intention to cause significant harm, provided that such harm results from the manipulative or exploitative AI-enabled practices.
> The prohibitions for such AI practices are complementary to the provisions contained in Directive 2005/29/EC of the European Parliament and of the Council , in particular unfair commercial practices leading to economic or financial harms to consumers are prohibited under all circumstances, irrespective of whether they are put in place through AI systems or otherwise.
> The prohibitions of manipulative and exploitative practices in this Regulation should not affect lawful practices in the context of medical treatment such as psychological treatment of a mental disease or physical rehabilitation, when those practices are carried out in accordance with the applicable law and medical standards, for example explicit consent of the individuals or their legal representatives.
> In addition, common and legitimate commercial practices, for example in the field of advertising, that comply with the applicable law should not, in themselves, be regarded as constituting harmful manipulative AI-enabled practices.

- **[2] Art. 5(1)(a)**

> AI Act › Article 5 › Prohibited AI practices › paragraph 1 › point (a)
> The following AI practices shall be prohibited:
> the placing on the market, the putting into service or the use of an AI system that deploys subliminal techniques beyond a person’s consciousness or purposefully manipulative or deceptive techniques, with the objective, or the effect of materially distorting the behaviour of a person or a group of persons by appreciably impairing their ability to make an informed decision, thereby causing them to take a decision that they would not have otherwise taken in a manner that causes or is reasonably likely to cause that person, another person or group of persons significant harm;

**Provisions the golden set expects**

- **Art. 5(1)(a)**

> AI Act › Article 5 › Prohibited AI practices › paragraph 1 › point (a)
> The following AI practices shall be prohibited:
> the placing on the market, the putting into service or the use of an AI system that deploys subliminal techniques beyond a person’s consciousness or purposefully manipulative or deceptive techniques, with the objective, or the effect of materially distorting the behaviour of a person or a group of persons by appreciably impairing their ability to make an informed decision, thereby causing them to take a decision that they would not have otherwise taken in a manner that causes or is reasonably likely to cause that person, another person or group of persons significant harm;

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

Note: [sonnet] Art. 5(1)(a) is paraphrased faithfully (subliminal, manipulative or deceptive techniques, material distortion, significant harm); Recital 29 is properly flagged as non-binding.

---

## 18. qa-0026 (en, factual)

<!-- id: qa-0026 -->

**Question:** What kind of rules will be set to ensure that AI regulatory sandboxes work the same way across the EU?

**Answer:**

> To ensure uniform implementation across the Union and economies of scale, common rules for the implementation of AI regulatory sandboxes and a framework for cooperation between the relevant authorities involved in their supervision should be established [1]. The Commission will adopt implementing acts that specify detailed arrangements for the establishment, development, implementation, operation, governance, and supervision of these sandboxes [2]. These acts must include common principles regarding eligibility, selection criteria, participation procedures, and the terms and conditions for participants [2]. Furthermore, these rules must ensure that administrative requirements are simple and streamlined across the Union to facilitate participation by SMEs and start-ups [4]. Participation in a sandbox established by a Member State or the European Data Protection Supervisor must also be mutually and uniformly recognised with the same legal effects across the Union [4].

**Passages the answer cites**

- **[1] Recital 139**

> AI Act › Recital 139
> The objectives of the AI regulatory sandboxes should be to foster AI innovation by establishing a controlled experimentation and testing environment in the development and pre-marketing phase with a view to ensuring compliance of the innovative AI systems with this Regulation and other relevant Union and national law.
> Moreover, the AI regulatory sandboxes should aim to enhance legal certainty for innovators and the competent authorities’ oversight and understanding of the opportunities, emerging risks and the impacts of AI use, to facilitate regulatory learning for authorities and undertakings, including with a view to future adaptions of the legal framework, to support cooperation and the sharing of best practices with the authorities involved in the AI regulatory sandbox, and to accelerate access to markets, including by removing barriers for SMEs, including start-ups.
> AI regulatory sandboxes should be widely available throughout the Union, and particular attention should be given to their accessibility for SMEs, including start-ups.
> The participation in the AI regulatory sandbox should focus on issues that raise legal uncertainty for providers and prospective providers to innovate, experiment with AI in the Union and contribute to evidence-based regulatory learning.
> The supervision of the AI systems in the AI regulatory sandbox should therefore cover their development, training, testing and validation before the systems are placed on the market or put into service, as well as the notion and occurrence of substantial modification that may require a new conformity assessment procedure.
> Any significant risks identified during the development and testing of such AI systems should result in adequate mitigation and, failing that, in the suspension of the development and testing process.
> Where appropriate, national competent authorities establishing AI regulatory sandboxes should cooperate with other relevant authorities, including those supervising the protection of fundamental rights, and could allow for the involvement of other actors within the AI ecosystem such as national or European standardisation organisations, notified bodies, testing and experimentation facilities, research and experimentation labs, European Digital Innovation Hubs and relevant stakeholder and civil society organisations.
> To ensure uniform implementation across the Union and economies of scale, it is appropriate to establish common rules for the AI regulatory sandboxes’ implementation and a framework for cooperation between the relevant authorities involved in the supervision of the sandboxes.
> AI regulatory sandboxes established under this Regulation should be without prejudice to other law allowing for the establishment of other sandboxes aiming to ensure compliance with law other than this Regulation.
> Where appropriate, relevant competent authorities in charge of those other regulatory sandboxes should consider the benefits of using those sandboxes also for the purpose of ensuring compliance of AI systems with this Regulation.
> Upon agreement between the national competent authorities and the participants in the AI regulatory sandbox, testing in real world conditions may also be operated and supervised in the framework of the AI regulatory sandbox.

- **[2] Art. 58(1)**

> AI Act › Article 58 › Detailed arrangements for, and functioning of, AI regulatory sandboxes › paragraph 1
> In order to avoid fragmentation across the Union, the Commission shall adopt implementing acts specifying the detailed arrangements for the establishment, development, implementation, operation, governance, and supervision of the AI regulatory sandboxes. Those implementing acts shall include common principles on the following issues:
> (a) eligibility and selection criteria for participation in the AI regulatory sandbox;
> (b) procedures for the application, participation, monitoring, exiting from and termination of the AI regulatory sandbox, including the sandbox plan and the exit report;
> (c) the terms and conditions applicable to the participants;
> (d) the detailed rules applicable to the governance of AI regulatory sandboxes covered pursuant to Article 57, including as regards the involvement of and supervision by the competent data protection authorities, where relevant, and the coordination and cooperation at national and Union level.
> Those implementing acts shall be adopted in accordance with the examination procedure referred to in Article 98(2).

- **[4] Art. 58(2)(g)**

> AI Act › Article 58 › Detailed arrangements for, and functioning of, AI regulatory sandboxes › paragraph 2 › point (g)
> The implementing acts referred to in paragraph 1 shall ensure:
> that procedures, processes and administrative requirements for application, selection, participation and exiting the AI regulatory sandbox are simple, easily intelligible, and clearly communicated in order to facilitate the participation of SMEs, including start-ups, with limited legal and administrative capacities and are streamlined across the Union, in order to avoid fragmentation and that participation in an AI regulatory sandbox established by a Member State, or by the European Data Protection Supervisor is mutually and uniformly recognised and carries the same legal effects across the Union;

**Provisions the golden set expects**

- **Art. 58(1)**

> AI Act › Article 58 › Detailed arrangements for, and functioning of, AI regulatory sandboxes › paragraph 1
> In order to avoid fragmentation across the Union, the Commission shall adopt implementing acts specifying the detailed arrangements for the establishment, development, implementation, operation, governance, and supervision of the AI regulatory sandboxes. Those implementing acts shall include common principles on the following issues:
> (a) eligibility and selection criteria for participation in the AI regulatory sandbox;
> (b) procedures for the application, participation, monitoring, exiting from and termination of the AI regulatory sandbox, including the sandbox plan and the exit report;
> (c) the terms and conditions applicable to the participants;
> (d) the detailed rules applicable to the governance of AI regulatory sandboxes covered pursuant to Article 57, including as regards the involvement of and supervision by the competent data protection authorities, where relevant, and the coordination and cooperation at national and Union level.
> Those implementing acts shall be adopted in accordance with the examination procedure referred to in Article 98(2).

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

Note: [sonnet] Art. 58(1) and 58(2)(g) support the answer, including common principles, streamlined procedures and mutual recognition; Recital 139 is correctly used only for the uniformity rationale.

---

## 19. qa-0070 (en, factual)

<!-- id: qa-0070 -->

**Question:** Does the AI Act cover software used by government agencies to help process asylum or visa applications?

**Answer:**

> Yes, the AI Act covers AI systems intended to be used by or on behalf of competent public authorities or Union institutions to assist in the examination of applications for asylum, visa, or residence permits [2]. These systems are classified as high-risk, provided their use is permitted under relevant Union or national law [2]. This includes systems used to assess the eligibility of the persons applying for a status and related assessments regarding the reliability of evidence [2].

**Passages the answer cites**

- **[2] Annex III, point 7(c)**

> AI Act › Annex III › High-risk AI systems referred to in Article 6(2) › point 7 › point (c)
> Migration, asylum and border control management, in so far as their use is permitted under relevant Union or national law:
> AI systems intended to be used by or on behalf of competent public authorities or by Union institutions, bodies, offices or agencies to assist competent public authorities for the examination of applications for asylum, visa or residence permits and for associated complaints with regard to the eligibility of the natural persons applying for a status, including related assessments of the reliability of evidence;

**Provisions the golden set expects**

- **Annex III, point 7(c)**

> AI Act › Annex III › High-risk AI systems referred to in Article 6(2) › point 7 › point (c)
> Migration, asylum and border control management, in so far as their use is permitted under relevant Union or national law:
> AI systems intended to be used by or on behalf of competent public authorities or by Union institutions, bodies, offices or agencies to assist competent public authorities for the examination of applications for asylum, visa or residence permits and for associated complaints with regard to the eligibility of the natural persons applying for a status, including related assessments of the reliability of evidence;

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

Note: [opus] The passage the model saw for Annex III point 7(c) carries the Annex III heading ('High-risk AI systems referred to in Article 6(2)') and the point 7 lead-in ('in so far as their use is permitted under relevant Union or national law'), so the classification and the condition are both backed by [2]. The answer prompt adds the parent lead-in to each passage.

---

## 20. qa-0017 (en, factual)

<!-- id: qa-0017 -->

**Question:** If my organization is a public authority, what do I need to do before I start using a high-risk AI system?

**Answer:**

> As a public authority, you must register yourself, select the system, and register its use in the EU database before putting a high-risk AI system listed in Annex III into service or use, except for those listed in point 2 of Annex III [3]. If you find that the high-risk AI system you intend to use has not been registered in the EU database, you must not use it and must inform the provider or distributor [6]. Additionally, if the system is intended for use in the workplace, you must inform workers' representatives and the affected workers that they will be subject to the use of the high-risk AI system [5]. Furthermore, you may be required to perform an assessment of the impact on fundamental rights prior to deployment [4]. Note that recitals are not binding [1][2][7].

**Passages the answer cites**

- **[1] Recital 131**

> AI Act › Recital 131
> In order to facilitate the work of the Commission and the Member States in the AI field as well as to increase the transparency towards the public, providers of high-risk AI systems other than those related to products falling within the scope of relevant existing Union harmonisation legislation, as well as providers who consider that an AI system listed in the high-risk use cases in an annex to this Regulation is not high-risk on the basis of a derogation, should be required to register themselves and information about their AI system in an EU database, to be established and managed by the Commission.
> Before using an AI system listed in the high-risk use cases in an annex to this Regulation, deployers of high-risk AI systems that are public authorities, agencies or bodies, should register themselves in such database and select the system that they envisage to use.
> Other deployers should be entitled to do so voluntarily.
> This section of the EU database should be publicly accessible, free of charge, the information should be easily navigable, understandable and machine-readable.
> The EU database should also be user-friendly, for example by providing search functionalities, including through keywords, allowing the general public to find relevant information to be submitted upon the registration of high-risk AI systems and on the use case of high-risk AI systems, set out in an annex to this Regulation, to which the high-risk AI systems correspond.
> Any substantial modification of high-risk AI systems should also be registered in the EU database.
> For high-risk AI systems in the area of law enforcement, migration, asylum and border control management, the registration obligations should be fulfilled in a secure non-public section of the EU database.
> Access to the secure non-public section should be strictly limited to the Commission as well as to market surveillance authorities with regard to their national section of that database.
> High-risk AI systems in the area of critical infrastructure should only be registered at national level.
> The Commission should be the controller of the EU database, in accordance with Regulation (EU) 2018/1725.
> In order to ensure the full functionality of the EU database, when deployed, the procedure for setting the database should include the development of functional specifications by the Commission and an independent audit report.
> The Commission should take into account cybersecurity risks when carrying out its tasks as data controller on the EU database.
> In order to maximise the availability and use of the EU database by the public, the EU database, including the information made available through it, should comply with requirements under the Directive (EU) 2019/882.

- **[2] Recital 96**

> AI Act › Recital 96
> In order to efficiently ensure that fundamental rights are protected, deployers of high-risk AI systems that are bodies governed by public law, or private entities providing public services and deployers of certain high-risk AI systems listed in an annex to this Regulation, such as banking or insurance entities, should carry out a fundamental rights impact assessment prior to putting it into use.
> Services important for individuals that are of public nature may also be provided by private entities.
> Private entities providing such public services are linked to tasks in the public interest such as in the areas of education, healthcare, social services, housing, administration of justice.
> The aim of the fundamental rights impact assessment is for the deployer to identify the specific risks to the rights of individuals or groups of individuals likely to be affected, identify measures to be taken in the case of a materialisation of those risks.
> The impact assessment should be performed prior to deploying the high-risk AI system, and should be updated when the deployer considers that any of the relevant factors have changed.
> The impact assessment should identify the deployer’s relevant processes in which the high-risk AI system will be used in line with its intended purpose, and should include a description of the period of time and frequency in which the system is intended to be used as well as of specific categories of natural persons and groups who are likely to be affected in the specific context of use.
> The assessment should also include the identification of specific risks of harm likely to have an impact on the fundamental rights of those persons or groups.
> While performing this assessment, the deployer should take into account information relevant to a proper assessment of the impact, including but not limited to the information given by the provider of the high-risk AI system in the instructions for use.
> In light of the risks identified, deployers should determine measures to be taken in the case of a materialisation of those risks, including for example governance arrangements in that specific context of use, such as arrangements for human oversight according to the instructions of use or, complaint handling and redress procedures, as they could be instrumental in mitigating risks to fundamental rights in concrete use-cases.
> After performing that impact assessment, the deployer should notify the relevant market surveillance authority.
> Where appropriate, to collect relevant information necessary to perform the impact assessment, deployers of high-risk AI system, in particular when AI systems are used in the public sector, could involve relevant stakeholders, including the representatives of groups of persons likely to be affected by the AI system, independent experts, and civil society organisations in conducting such impact assessments and designing measures to be taken in the case of materialisation of the risks.
> The European Artificial Intelligence Office (AI Office) should develop a template for a questionnaire in order to facilitate compliance and reduce the administrative burden for deployers.

- **[3] Art. 49(3)**

> AI Act › Article 49 › Registration › paragraph 3
> Before putting into service or using a high-risk AI system listed in Annex III, with the exception of high-risk AI systems listed in point 2 of Annex III, deployers that are public authorities, Union institutions, bodies, offices or agencies or persons acting on their behalf shall register themselves, select the system and register its use in the EU database referred to in Article 71.

- **[4] Art. 27(1)(f)**

> AI Act › Article 27 › Fundamental rights impact assessment for high-risk AI systems › paragraph 1 › point (f)
> Prior to deploying a high-risk AI system referred to in Article 6(2), with the exception of high-risk AI systems intended to be used in the area listed in point 2 of Annex III, deployers that are bodies governed by public law, or are private entities providing public services, and deployers of high-risk AI systems referred to in points 5 (b) and (c) of Annex III, shall perform an assessment of the impact on fundamental rights that the use of such system may produce. For that purpose, deployers shall perform an assessment consisting of:
> the measures to be taken in the case of the materialisation of those risks, including the arrangements for internal governance and complaint mechanisms.

- **[5] Art. 26(7)**

> AI Act › Article 26 › Obligations of deployers of high-risk AI systems › paragraph 7
> Before putting into service or using a high-risk AI system at the workplace, deployers who are employers shall inform workers’ representatives and the affected workers that they will be subject to the use of the high-risk AI system. This information shall be provided, where applicable, in accordance with the rules and procedures laid down in Union and national law and practice on information of workers and their representatives.

- **[6] Art. 26(8)**

> AI Act › Article 26 › Obligations of deployers of high-risk AI systems › paragraph 8
> Deployers of high-risk AI systems that are public authorities, or Union institutions, bodies, offices or agencies shall comply with the registration obligations referred to in Article 49. When such deployers find that the high-risk AI system that they envisage using has not been registered in the EU database referred to in Article 71, they shall not use that system and shall inform the provider or the distributor.

- **[7] Recital 81**

> AI Act › Recital 81
> The provider should establish a sound quality management system, ensure the accomplishment of the required conformity assessment procedure, draw up the relevant documentation and establish a robust post-market monitoring system. Providers of high-risk AI systems that are subject to obligations regarding quality management systems under relevant sectoral Union law should have the possibility to include the elements of the quality management system provided for in this Regulation as part of the existing quality management system provided for in that other sectoral Union law. The complementarity between this Regulation and existing sectoral Union law should also be taken into account in future standardisation activities or guidance adopted by the Commission. Public authorities which put into service high-risk AI systems for their own use may adopt and implement the rules for the quality management system as part of the quality management system adopted at a national or regional level, as appropriate, taking into account the specificities of the sector and the competences and organisation of the public authority concerned.

**Provisions the golden set expects**

- **Art. 49(3)**

> AI Act › Article 49 › Registration › paragraph 3
> Before putting into service or using a high-risk AI system listed in Annex III, with the exception of high-risk AI systems listed in point 2 of Annex III, deployers that are public authorities, Union institutions, bodies, offices or agencies or persons acting on their behalf shall register themselves, select the system and register its use in the EU database referred to in Article 71.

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

Note: [opus] Art. 49(3), 26(8) and 26(7) are applied accurately. The passage behind [4] (Art. 27(1)(f)) includes the Art. 27(1) lead-in that requires public-law bodies to carry out a fundamental rights impact assessment before deploying Art. 6(2) systems (point 2 excepted), so 'may be required' is backed and fairly hedged. Art. 26(7) depends on use at the workplace and is not needed in the golden set.

---

## 21. qa-0048 (en, factual)

<!-- id: qa-0048 -->

**Question:** If a regulatory authority asks for our system's automatic logs, are we required to provide them?

**Answer:**

> Upon a reasoned request by a competent authority, providers must give that authority access to the automatically generated logs of a high-risk AI system, provided the logs are under the provider's control [1]. If you have an authorised representative, they are empowered to provide a competent authority with all necessary information and documentation to demonstrate conformity, which includes providing access to these logs if they are under the provider's control [5]. Additionally, high-risk AI systems must be designed to technically allow for the automatic recording of events (logs) throughout the system's lifetime [8].

**Passages the answer cites**

- **[1] Art. 21(2)**

> AI Act › Article 21 › Cooperation with competent authorities › paragraph 2
> Upon a reasoned request by a competent authority, providers shall also give the requesting competent authority, as applicable, access to the automatically generated logs of the high-risk AI system referred to in Article 12(1), to the extent such logs are under their control.

- **[5] Art. 22(3)(c)**

> AI Act › Article 22 › Authorised representatives of providers of high-risk AI systems › paragraph 3 › point (c)
> The authorised representative shall perform the tasks specified in the mandate received from the provider. It shall provide a copy of the mandate to the market surveillance authorities upon request, in one of the official languages of the institutions of the Union, as indicated by the competent authority. For the purposes of this Regulation, the mandate shall empower the authorised representative to carry out the following tasks:
> provide a competent authority, upon a reasoned request, with all the information and documentation, including that referred to in point (b) of this subparagraph, necessary to demonstrate the conformity of a high-risk AI system with the requirements set out in Section 2, including access to the logs, as referred to in Article 12(1), automatically generated by the high-risk AI system, to the extent such logs are under the control of the provider;

- **[8] Art. 12(1)**

> AI Act › Article 12 › Record-keeping › paragraph 1
> High-risk AI systems shall technically allow for the automatic recording of events (logs) over the lifetime of the system.

**Provisions the golden set expects**

- **Art. 21(2)**

> AI Act › Article 21 › Cooperation with competent authorities › paragraph 2
> Upon a reasoned request by a competent authority, providers shall also give the requesting competent authority, as applicable, access to the automatically generated logs of the high-risk AI system referred to in Article 12(1), to the extent such logs are under their control.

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

Note: [sonnet] Art. 21(2) requires providers to give logs on reasoned request, to the extent under their control; Art. 22(3)(c) covers the authorised representative; Art. 12(1) is accurate context.

---

## 22. qa-0089 (en, factual)

<!-- id: qa-0089 -->

**Question:** How can my company prove that our general-purpose AI model meets the required legal standards?

**Answer:**

> Your company may rely on codes of practice to demonstrate compliance with certain obligations until a harmonised standard is published [4]. If you comply with European harmonised standards, you receive a presumption of conformity as long as those standards cover the relevant obligations [4]. If your company does not follow an approved code of practice or a European harmonised standard, you must demonstrate alternative adequate means of compliance for the Commission to assess [4]. Additionally, recitals (which are not binding) suggest that providers should be able to demonstrate compliance using alternative adequate means if codes of practice or harmonised standards are unavailable or if the provider chooses not to use them [5].

**Passages the answer cites**

- **[4] Art. 53(4)**

> AI Act › Article 53 › Obligations for providers of general-purpose AI models › paragraph 4
> Providers of general-purpose AI models may rely on codes of practice within the meaning of Article 56 to demonstrate compliance with the obligations set out in paragraph 1 of this Article, until a harmonised standard is published. Compliance with European harmonised standards grants providers the presumption of conformity to the extent that those standards cover those obligations. Providers of general-purpose AI models who do not adhere to an approved code of practice or do not comply with a European harmonised standard shall demonstrate alternative adequate means of compliance for assessment by the Commission.

- **[5] Recital 117**

> AI Act › Recital 117
> The codes of practice should represent a central tool for the proper compliance with the obligations provided for under this Regulation for providers of general-purpose AI models. Providers should be able to rely on codes of practice to demonstrate compliance with the obligations. By means of implementing acts, the Commission may decide to approve a code of practice and give it a general validity within the Union, or, alternatively, to provide common rules for the implementation of the relevant obligations, if, by the time this Regulation becomes applicable, a code of practice cannot be finalised or is not deemed adequate by the AI Office. Once a harmonised standard is published and assessed as suitable to cover the relevant obligations by the AI Office, compliance with a European harmonised standard should grant providers the presumption of conformity. Providers of general-purpose AI models should furthermore be able to demonstrate compliance using alternative adequate means, if codes of practice or harmonised standards are not available, or they choose not to rely on those.

**Provisions the golden set expects**

- **Art. 53(4)**

> AI Act › Article 53 › Obligations for providers of general-purpose AI models › paragraph 4
> Providers of general-purpose AI models may rely on codes of practice within the meaning of Article 56 to demonstrate compliance with the obligations set out in paragraph 1 of this Article, until a harmonised standard is published. Compliance with European harmonised standards grants providers the presumption of conformity to the extent that those standards cover those obligations. Providers of general-purpose AI models who do not adhere to an approved code of practice or do not comply with a European harmonised standard shall demonstrate alternative adequate means of compliance for assessment by the Commission.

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

Note: [sonnet] Art. 53(4) gives codes of practice, presumption of conformity via harmonised standards, and alternative adequate means; Recital 117 is correctly flagged as non-binding.

---

## 23. qa-0117 (it, factual)

<!-- id: qa-0117 -->

**Question:** Come posso ricevere assistenza tecnica o amministrativa per utilizzare la banca dati dell'UE?

**Answer:**

> La Commissione è la titolare del trattamento della banca dati dell'UE [1]. Essa mette a disposizione dei fornitori, dei potenziali fornitori e dei deployer un adeguato sostegno tecnico e amministrativo [1].

**Passages the answer cites**

- **[1] Art. 71, par. 6**

> AI Act › Articolo 71 › Banca dati dell'UE per i sistemi di IA ad alto rischio elencati nell'allegato III › paragrafo 6
> La Commissione è il titolare del trattamento della banca dati dell'UE. Essa mette a disposizione dei fornitori, dei potenziali fornitori e dei deployer un adeguato sostegno tecnico e amministrativo. La banca dati dell'UE è conforme ai requisiti di accessibilità applicabili.

**Provisions the golden set expects**

- **Art. 71, par. 6**

> AI Act › Articolo 71 › Banca dati dell'UE per i sistemi di IA ad alto rischio elencati nell'allegato III › paragrafo 6
> La Commissione è il titolare del trattamento della banca dati dell'UE. Essa mette a disposizione dei fornitori, dei potenziali fornitori e dei deployer un adeguato sostegno tecnico e amministrativo. La banca dati dell'UE è conforme ai requisiti di accessibilità applicabili.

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

Note: [sonnet] Art. 71(6) says the Commission is controller and provides technical and administrative support; the answer matches it.

---

## 24. qa-0068 (en, factual)

<!-- id: qa-0068 -->

**Question:** What is the purpose of Regulation (EU) 2019/818?

**Answer:**

> Regulation (EU) 2019/818 establishes a framework for interoperability between EU information systems in the field of police and judicial cooperation, asylum and migration [1]. It also amends Regulations (EU) 2018/1726, (EU) 2018/1862 and (EU) 2019/816 [1].

**Passages the answer cites**

- **[1] Annex X, point 7**

> AI Act › Annex X › 7. Interoperability
> (a) Regulation (EU) 2019/817 of the European Parliament and of the Council of 20 May 2019 on establishing a framework for interoperability between EU information systems in the field of borders and visa and amending Regulations (EC) No 767/2008, (EU) 2016/399, (EU) 2017/2226, (EU) 2018/1240, (EU) 2018/1726 and (EU) 2018/1861 of the European Parliament and of the Council and Council Decisions 2004/512/EC and 2008/633/JHA (OJ L 135, 22.5.2019, p. 27).
> (b) Regulation (EU) 2019/818 of the European Parliament and of the Council of 20 May 2019 on establishing a framework for interoperability between EU information systems in the field of police and judicial cooperation, asylum and migration and amending Regulations (EU) 2018/1726, (EU) 2018/1862 and (EU) 2019/816 (OJ L 135, 22.5.2019, p. 85).

**Provisions the golden set expects**

- **Annex X, point 7(b)**

> (from aia/anx_X/pt_7)
> AI Act › Annex X › 7. Interoperability
> (a) Regulation (EU) 2019/817 of the European Parliament and of the Council of 20 May 2019 on establishing a framework for interoperability between EU information systems in the field of borders and visa and amending Regulations (EC) No 767/2008, (EU) 2016/399, (EU) 2017/2226, (EU) 2018/1240, (EU) 2018/1726 and (EU) 2018/1861 of the European Parliament and of the Council and Council Decisions 2004/512/EC and 2008/633/JHA (OJ L 135, 22.5.2019, p. 27).
> (b) Regulation (EU) 2019/818 of the European Parliament and of the Council of 20 May 2019 on establishing a framework for interoperability between EU information systems in the field of police and judicial cooperation, asylum and migration and amending Regulations (EU) 2018/1726, (EU) 2018/1862 and (EU) 2019/816 (OJ L 135, 22.5.2019, p. 85).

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

Note: [sonnet] Annex X point 7(b) only gives the title of Reg. 2019/818 (interoperability framework for police/judicial cooperation, asylum, migration); the answer restates it faithfully, though it is a title, not a stated purpose.

---

## 25. qa-0148 (it, factual)

<!-- id: qa-0148 -->

**Question:** Cosa deve includere la documentazione riguardo ai cambiamenti apportati al sistema durante il suo utilizzo?

**Answer:**

> La documentazione tecnica deve includere una descrizione delle modifiche pertinenti apportate dal fornitore al sistema durante il suo ciclo di vita [1]. Per i sistemi di IA ad alto rischio, le istruzioni per l'uso devono contenere le eventuali modifiche apportate al sistema e alle sue prestazioni che siano state predeterminate dal fornitore al momento della valutazione iniziale della conformità [2]. Inoltre, la documentazione deve riportare le procedure di prova e i relativi log, anche per quanto riguarda le modifiche predeterminate [6].

**Passages the answer cites**

- **[1] Allegato IV, punto 6**

> AI Act › Allegato IV › Documentazione tecnica di cui all'articolo 11, paragrafo 1 › punto 6
> La documentazione tecnica di cui all'articolo 11, paragrafo 1, deve includere almeno le seguenti informazioni, a seconda dell'applicabilità al pertinente sistema di IA.
> Una descrizione delle modifiche pertinenti apportate dal fornitore al sistema durante il suo ciclo di vita.

- **[2] Art. 13, par. 3, lett. c)**

> AI Act › Articolo 13 › Trasparenza e fornitura di informazioni ai deployer › paragrafo 3 › lettera c)
> Le istruzioni per l'uso contengono almeno le informazioni seguenti:
> le eventuali modifiche apportate al sistema di IA ad alto rischio e alle sue prestazioni, che sono state predeterminate dal fornitore al momento della valutazione iniziale della conformità;

- **[6] Allegato IV, punto 2, lett. g)**

> AI Act › Allegato IV › Documentazione tecnica di cui all'articolo 11, paragrafo 1 › punto 2 › lettera g)
> Una descrizione dettagliata degli elementi del sistema di IA e del processo relativo al suo sviluppo, compresi:
> le procedure di convalida e di prova utilizzate, comprese le informazioni sui dati di convalida e di prova utilizzati e sulle loro principali caratteristiche; le metriche utilizzate per misurare l'accuratezza, la robustezza e la conformità ad altri requisiti pertinenti di cui al capo III, sezione 2, nonché gli impatti potenzialmente discriminatori; i log delle prove e tutte le relazioni di prova corredate di data e firma delle persone responsabili, anche per quanto riguarda le modifiche predeterminate di cui alla lettera f);

**Provisions the golden set expects**

- **Allegato IV, punto 6**

> AI Act › Allegato IV › Documentazione tecnica di cui all'articolo 11, paragrafo 1 › punto 6
> La documentazione tecnica di cui all'articolo 11, paragrafo 1, deve includere almeno le seguenti informazioni, a seconda dell'applicabilità al pertinente sistema di IA.
> Una descrizione delle modifiche pertinenti apportate dal fornitore al sistema durante il suo ciclo di vita.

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

Note: [sonnet] Annex IV point 6 (changes over lifecycle) answers it; Art. 13(3)(c) (predetermined changes in instructions for use) and Annex IV 2(f) also answer; the answer's use of 2(g) test logs is supported by the text.

---

## 26. qa-0132 (it, factual)

<!-- id: qa-0132 -->

**Question:** Cosa fa l'Ufficio per l'IA per aiutare le aziende a rispettare correttamente le regole?

**Answer:**

> L'ufficio per l'IA intraprende diverse azioni per supportare gli operatori, come fornire modelli standardizzati per i settori interessati [7]. Può inoltre sviluppare e gestire una piattaforma informativa unica che offra informazioni facili da usare su tutto il regolamento per tutti gli operatori nell'Unione [7]. Per aumentare la consapevolezza, l'ufficio può organizzare campagne di comunicazione adeguate per sensibilizzare sugli obblighi previsti [7]. Prima di richiedere l'adozione di misure, l'ufficio può anche avviare un dialogo strutturato con l'operatore del sistema di IA [2].

**Passages the answer cites**

- **[2] Art. 75c, par. 3**

> AI Act › Articolo 75 quater › Non conformità, sanzioni pecuniarie e penalità di mora › paragrafo 3
> Nella decisione a norma del paragrafo 1 del presente articolo, l'ufficio per l'IA ordina, se del caso, all'operatore interessato di adottare le misure necessarie per garantire la conformità alle pertinenti disposizioni del presente regolamento entro un termine ragionevole ivi specificato e di fornire informazioni sulle misure che l'operatore intende adottare per conformarsi alla decisione. L'operatore interessato fornisce all'ufficio per l'IA una descrizione delle misure adottate per garantire il rispetto della decisione in seguito alla loro attuazione. Prima di chiedere l'adozione di qualsiasi misura, l'ufficio per l'IA può avviare un dialogo strutturato con l'operatore del sistema di IA in questione. Nel corso di tale dialogo, l'operatore può proporre di assumersi impegni conformemente all'articolo 75 ter.

- **[7] Art. 62, par. 3**

> AI Act › Articolo 62 › Misure per i fornitori e i deployer, in particolare le PMI, comprese le start-up › paragrafo 3
> L'ufficio per l'IA intraprende le azioni seguenti:
> a) fornire modelli standardizzati per i settori contemplati dal presente regolamento, come specificato dal comitato nella sua richiesta;
> b) sviluppare e mantenere una piattaforma unica di informazione che fornisce informazioni di facile uso in relazione al presente regolamento per tutti gli operatori in tutta l'Unione;
> c) organizzare adeguate campagne di comunicazione per sensibilizzare in merito agli obblighi derivanti dal presente regolamento;
> d) valutare e promuovere la convergenza delle migliori pratiche nelle procedure di appalto pubblico in relazione ai sistemi di IA.

**Provisions the golden set expects**

- **Art. 56, par. 1**

> AI Act › Articolo 56 › Codici di buone pratiche › paragrafo 1
> L'ufficio per l'IA incoraggia e agevola l'elaborazione di codici di buone pratiche a livello dell'Unione al fine di contribuire alla corretta applicazione del presente regolamento, tenendo conto degli approcci internazionali.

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

Note: [opus] The Art. 62(3)(a)-(c) and Art. 75c(3) statements match their passages; rendering 'shall' as 'may' softens the force but adds nothing. The answer misses the codes of practice (Art. 56(1), the expected provision) and the Art. 27(5) questionnaire template. Art. 62(3) is already acceptable, so the golden set is right.

---

## 27. qa-0159 (it, factual)

<!-- id: qa-0159 -->

**Question:** Quali sono i regolamenti europei che riguardano la riforma del sistema di informazione visti?

**Answer:**

> I regolamenti europei che riguardano la riforma del sistema di informazione visti sono il Regolamento (UE) 2021/1133 del 7 luglio 2021 [1] e il Regolamento (UE) 2021/1134 del 7 luglio 2021 [1].

**Passages the answer cites**

- **[1] Allegato X, punto 2**

> AI Act › Allegato X › 2. Sistema di informazione visti
> a) Regolamento (UE) 2021/1133 del Parlamento europeo e del Consiglio, del 7 luglio 2021, che modifica i regolamenti (UE) n, 603/2013, (UE) 2016/794, (UE) 2018/1862, (UE) 2019/816 e (UE) 2019/818 per quanto riguarda la definizione delle condizioni di accesso agli altri sistemi di informazione dell'UE ai fini del sistema di informazione visti (GU L 248 del 13.7.2021, pag. 1);
> b) regolamento (UE) 2021/1134 del Parlamento europeo e del Consiglio, del 7 luglio 2021, che modifica i regolamenti (CE) n, 767/2008, (CE) n, 810/2009, (UE) 2016/399, (UE) 2017/2226, (UE) 2018/1240, (UE) 2018/1860, (UE) 2018/1861, (UE) 2019/817 e (UE) 2019/1896 del Parlamento europeo e del Consiglio e che abroga le decisioni 2004/512/CE e 2008/633/GAI del Consiglio, ai fini della riforma del sistema di informazione visti (GU L 248 del 13.7.2021, pag. 11)

**Provisions the golden set expects**

- **Allegato X, punto 2**

> AI Act › Allegato X › 2. Sistema di informazione visti
> a) Regolamento (UE) 2021/1133 del Parlamento europeo e del Consiglio, del 7 luglio 2021, che modifica i regolamenti (UE) n, 603/2013, (UE) 2016/794, (UE) 2018/1862, (UE) 2019/816 e (UE) 2019/818 per quanto riguarda la definizione delle condizioni di accesso agli altri sistemi di informazione dell'UE ai fini del sistema di informazione visti (GU L 248 del 13.7.2021, pag. 1);
> b) regolamento (UE) 2021/1134 del Parlamento europeo e del Consiglio, del 7 luglio 2021, che modifica i regolamenti (CE) n, 767/2008, (CE) n, 810/2009, (UE) 2016/399, (UE) 2017/2226, (UE) 2018/1240, (UE) 2018/1860, (UE) 2018/1861, (UE) 2019/817 e (UE) 2019/1896 del Parlamento europeo e del Consiglio e che abroga le decisioni 2004/512/CE e 2008/633/GAI del Consiglio, ai fini della riforma del sistema di informazione visti (GU L 248 del 13.7.2021, pag. 11)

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

Note: [opus] Annex X point 2 (headed 'Sistema di informazione visti') lists exactly Regulations 2021/1133 and 2021/1134 of 7 July 2021, which together are the VIS package; the answer only names them and their date as [1] gives them, and the 'riforma' wording comes from the question, so it is not an added claim.

---

## 28. qa-0074 (en, factual)

<!-- id: qa-0074 -->

**Question:** What is the purpose of Regulation (EU) 2021/1133?

**Answer:**

> Regulation (EU) 2021/1133 amends Regulations (EU) No 603/2013, (EU) 2016/794, (EU) 2018/1862, (EU) 2019/816 and (EU) 2019/818 [1]. Its purpose is to establish the conditions for accessing other EU information systems for the purposes of the Visa Information System [1].

**Passages the answer cites**

- **[1] Annex X, point 2**

> AI Act › Annex X › 2. Visa Information System
> (a) Regulation (EU) 2021/1133 of the European Parliament and of the Council of 7 July 2021 amending Regulations (EU) No 603/2013, (EU) 2016/794, (EU) 2018/1862, (EU) 2019/816 and (EU) 2019/818 as regards the establishment of the conditions for accessing other EU information systems for the purposes of the Visa Information System (OJ L 248, 13.7.2021, p. 1).
> (b) Regulation (EU) 2021/1134 of the European Parliament and of the Council of 7 July 2021 amending Regulations (EC) No 767/2008, (EC) No 810/2009, (EU) 2016/399, (EU) 2017/2226, (EU) 2018/1240, (EU) 2018/1860, (EU) 2018/1861, (EU) 2019/817 and (EU) 2019/1896 of the European Parliament and of the Council and repealing Council Decisions 2004/512/EC and 2008/633/JHA, for the purpose of reforming the Visa Information System (OJ L 248, 13.7.2021, p. 11).

**Provisions the golden set expects**

- **Annex X, point 2(a)**

> (from aia/anx_X/pt_2)
> AI Act › Annex X › 2. Visa Information System
> (a) Regulation (EU) 2021/1133 of the European Parliament and of the Council of 7 July 2021 amending Regulations (EU) No 603/2013, (EU) 2016/794, (EU) 2018/1862, (EU) 2019/816 and (EU) 2019/818 as regards the establishment of the conditions for accessing other EU information systems for the purposes of the Visa Information System (OJ L 248, 13.7.2021, p. 1).
> (b) Regulation (EU) 2021/1134 of the European Parliament and of the Council of 7 July 2021 amending Regulations (EC) No 767/2008, (EC) No 810/2009, (EU) 2016/399, (EU) 2017/2226, (EU) 2018/1240, (EU) 2018/1860, (EU) 2018/1861, (EU) 2019/817 and (EU) 2019/1896 of the European Parliament and of the Council and repealing Council Decisions 2004/512/EC and 2008/633/JHA, for the purpose of reforming the Visa Information System (OJ L 248, 13.7.2021, p. 11).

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

Note: [sonnet] Annex X point 2(a) states Reg. 2021/1133 amends the listed regulations as regards conditions for accessing other EU information systems for the VIS; the answer matches.

---

## 29. qa-0145 (it, factual)

<!-- id: qa-0145 -->

**Question:** Quali informazioni tecniche devo fornire riguardo allo sviluppo di un modello di intelligenza artificiale per uso generale?

**Answer:**

> Per lo sviluppo di un modello di IA per finalità generali, è necessaria una descrizione dettagliata degli elementi del modello e del relativo processo di sviluppo [2]. Questa documentazione deve includere le specifiche di progettazione e di addestramento, spiegando le metodologie utilizzate, le scelte progettuali e le ipotesi formulate [8]. Occorre inoltre fornire informazioni sui dati usati per l'addestramento, la prova e la convalida, specificando tipo, provenienza, metodologie di organizzazione e i metodi per rilevare distorsioni o l'inadeguatezza delle fonti [3]. Infine, devono essere indicati i mezzi tecnici necessari per integrare il modello in altri sistemi di IA [7].

**Passages the answer cites**

- **[2] Allegato XI, Sezione 1, punto 2**

> Una descrizione dettagliata degli elementi del modello di cui al punto 1 e informazioni pertinenti sul processo di sviluppo, compresi gli elementi seguenti:
> Per quanto riguarda la lettera e), se il consumo energetico del modello non è noto, il consumo energetico può basarsi su informazioni relative alle risorse computazionali utilizzate.
> i mezzi tecnici (ad esempio istruzioni per l'uso, infrastruttura, strumenti) necessari per integrare il modello di IA per finalità generali nei sistemi di IA;
> le specifiche di progettazione del modello e del processo di addestramento, comprese le metodologie e le tecniche di addestramento, le principali scelte progettuali, comprese le motivazioni e le ipotesi formulate; gli aspetti che il modello è progettato per ottimizzare e la pertinenza dei diversi parametri, se del caso;
> informazioni sui dati utilizzati per l'addestramento, la prova e la convalida, se del caso, compresi il tipo e la provenienza dei dati e le metodologie di organizzazione (ad esempio pulizia, filtraggio, ecc.), il numero di punti di dati, la loro portata e le principali caratteristiche; il modo in cui i dati sono stati ottenuti e selezionati e tutte le altre misure per rilevare l'inadeguatezza delle fonti di dati e i metodi per rilevare distorsioni identificabili, se del caso;
> le risorse computazionali utilizzate per addestrare il modello (ad esempio il numero di operazioni in virgola mobile), il tempo di addestramento e altri dettagli pertinenti relativi all'addestramento;
> il consumo energetico noto o stimato del modello.

- **[3] Allegato XI, Sezione 1, punto 2, lett. c)**

> AI Act › Allegato XI › Documentazione tecnica di cui all'articolo 53, paragrafo 1, lettera a) — documentazione tecnica per i fornitori di modelli di IA per finalità generali › Sezione 1 › punto 2 › lettera c)
> Una descrizione dettagliata degli elementi del modello di cui al punto 1 e informazioni pertinenti sul processo di sviluppo, compresi gli elementi seguenti:
> informazioni sui dati utilizzati per l'addestramento, la prova e la convalida, se del caso, compresi il tipo e la provenienza dei dati e le metodologie di organizzazione (ad esempio pulizia, filtraggio, ecc.), il numero di punti di dati, la loro portata e le principali caratteristiche; il modo in cui i dati sono stati ottenuti e selezionati e tutte le altre misure per rilevare l'inadeguatezza delle fonti di dati e i metodi per rilevare distorsioni identificabili, se del caso;

- **[7] Allegato XI, Sezione 1, punto 2, lett. a)**

> AI Act › Allegato XI › Documentazione tecnica di cui all'articolo 53, paragrafo 1, lettera a) — documentazione tecnica per i fornitori di modelli di IA per finalità generali › Sezione 1 › punto 2 › lettera a)
> Una descrizione dettagliata degli elementi del modello di cui al punto 1 e informazioni pertinenti sul processo di sviluppo, compresi gli elementi seguenti:
> i mezzi tecnici (ad esempio istruzioni per l'uso, infrastruttura, strumenti) necessari per integrare il modello di IA per finalità generali nei sistemi di IA;

- **[8] Allegato XI, Sezione 1, punto 2, lett. b)**

> AI Act › Allegato XI › Documentazione tecnica di cui all'articolo 53, paragrafo 1, lettera a) — documentazione tecnica per i fornitori di modelli di IA per finalità generali › Sezione 1 › punto 2 › lettera b)
> Una descrizione dettagliata degli elementi del modello di cui al punto 1 e informazioni pertinenti sul processo di sviluppo, compresi gli elementi seguenti:
> le specifiche di progettazione del modello e del processo di addestramento, comprese le metodologie e le tecniche di addestramento, le principali scelte progettuali, comprese le motivazioni e le ipotesi formulate; gli aspetti che il modello è progettato per ottimizzare e la pertinenza dei diversi parametri, se del caso;

**Provisions the golden set expects**

- **Allegato XI, Sezione 1, punto 2**

> Una descrizione dettagliata degli elementi del modello di cui al punto 1 e informazioni pertinenti sul processo di sviluppo, compresi gli elementi seguenti:
> Per quanto riguarda la lettera e), se il consumo energetico del modello non è noto, il consumo energetico può basarsi su informazioni relative alle risorse computazionali utilizzate.
> i mezzi tecnici (ad esempio istruzioni per l'uso, infrastruttura, strumenti) necessari per integrare il modello di IA per finalità generali nei sistemi di IA;
> le specifiche di progettazione del modello e del processo di addestramento, comprese le metodologie e le tecniche di addestramento, le principali scelte progettuali, comprese le motivazioni e le ipotesi formulate; gli aspetti che il modello è progettato per ottimizzare e la pertinenza dei diversi parametri, se del caso;
> informazioni sui dati utilizzati per l'addestramento, la prova e la convalida, se del caso, compresi il tipo e la provenienza dei dati e le metodologie di organizzazione (ad esempio pulizia, filtraggio, ecc.), il numero di punti di dati, la loro portata e le principali caratteristiche; il modo in cui i dati sono stati ottenuti e selezionati e tutte le altre misure per rilevare l'inadeguatezza delle fonti di dati e i metodi per rilevare distorsioni identificabili, se del caso;
> le risorse computazionali utilizzate per addestrare il modello (ad esempio il numero di operazioni in virgola mobile), il tempo di addestramento e altri dettagli pertinenti relativi all'addestramento;
> il consumo energetico noto o stimato del modello.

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

Note: [sonnet] Annex XI Section 1 point 2 lists (a) technical means, (b) design specs, (c) data, (d) compute resources and training time, (e) energy consumption; the answer omits (d) and (e).

---

## 30. qa-0051 (en, factual)

<!-- id: qa-0051 -->

**Question:** If we are developing a high-risk AI system, do we need to involve an external third-party organization to certify it?

**Answer:**

> As a general rule, the conformity assessment of high-risk AI systems should be carried out by the provider under their own responsibility [1]. An exception to this rule is AI systems intended to be used for biometrics, which require third-party conformity assessment [1]. If the high-risk AI system is a safety component of a product covered by specific Union harmonisation legislation, the manufacturer is not required to choose a third-party assessment procedure just because the product includes a high-risk AI system, unless that legislation requires it [2]. Furthermore, the classification of a system as high-risk does not automatically require a third-party conformity assessment involving a notified body if the relevant Union harmonisation legislation allows for other options, such as relying on harmonised standards [3].

**Passages the answer cites**

- **[1] Recital 125**

> AI Act › Recital 125
> Given the complexity of high-risk AI systems and the risks that are associated with them, it is important to develop an adequate conformity assessment procedure for high-risk AI systems involving notified bodies, so-called third party conformity assessment. However, given the current experience of professional pre-market certifiers in the field of product safety and the different nature of risks involved, it is appropriate to limit, at least in an initial phase of application of this Regulation, the scope of application of third-party conformity assessment for high-risk AI systems other than those related to products. Therefore, the conformity assessment of such systems should be carried out as a general rule by the provider under its own responsibility, with the only exception of AI systems intended to be used for biometrics.

- **[2] Art. 43(3)**

> AI Act › Article 43 › Conformity assessment › paragraph 3
> For high-risk AI systems covered by the Union harmonisation legislation listed in Section A of Annex I, the provider of the system shall follow the relevant conformity assessment procedure as required in accordance with the relevant Union harmonisation legislation. The requirements set out in Section 2 of this Chapter shall apply to those high-risk AI systems and shall be part of that assessment. Assessment of the quality management system set out in Article 17 shall also be undertaken, and points 3, 4.3, 4.4. and 4.5, the fifth paragraph of point 4.6 and point 5 of Annex VII shall apply.
> For the purposes of that conformity assessment, notified bodies which have been notified under the Union harmonisation legislation listed in Section A of Annex I shall have the power to assess the conformity of high-risk AI systems with the requirements set out in Section 2 of this Chapter, provided that the compliance of those notified bodies with the requirements laid down in Article 31(4), (5), (10) and (11) has been assessed in the context of the notification procedure in accordance with the relevant Union harmonisation legislation, which is evidenced through the assessment as part of the existing notification. Without prejudice to Article 28, such notified bodies which have been notified under the Union harmonisation legislation in Section A of Annex I, shall apply for designation in accordance with Section 4 of this Chapter by 28 January 2028.
> Where Union harmonisation legislation listed in Section A of Annex I provides the product manufacturer with an option to rely on a conformity assessment that does not involve a third-party, provided that that manufacturer has applied harmonised standards to ensure compliance with all the relevant requirements, that manufacturer may use that option only if it has also applied harmonised standards or, where applicable, common specifications referred to in Article 41, covering all requirements set out in Section 2 of this Chapter. The classification of a product as a high-risk AI system in accordance with Article 6(1) does not affect the choice of the conformity assessment procedure provided to the manufacturers of products covered by Union harmonisation legislation listed in Section A of Annex I, including, where applicable, an option to rely on harmonised standards. The manufacturers of such products are not required to choose a conformity assessment procedure involving third-party conformity assessment only because the product includes a high-risk AI system as a safety component, if this is not required by the Union harmonisation legislation listed in Section A of Annex I.
> Where a high-risk AI system is both covered by the Union harmonisation legislation listed in Section A of Annex I and it falls within one of the categories listed in Annex III, the provider of that system shall follow the relevant conformity assessment procedure as required pursuant to the relevant Union harmonisation legislation listed in Section A of Annex I.

- **[3] Digital Omnibus on AI, Recital 20**

> Digital Omnibus on AI › Recital 20
> In accordance with Article 6(1) of Regulation (EU) 2024/1689, AI systems are classified as high-risk where an AI system that is a component of a product covered by Union harmonisation legislation listed in Section A of Annex I to that Regulation is a safety component and that product requires a third-party conformity assessment. The requirement that such product must require a third-party conformity assessment, however, does not affect the choice of the manufacturer regarding the conformity assessment procedure for such product. Where Union harmonisation legislation listed in Section A of Annex I allows to choose a conformity assessment procedure based on harmonised standards amongst conformity assessment procedures, this possibility remains applicable also to products in which a high-risk AI system is embedded. Article 6(1) of Regulation (EU) 2024/1689 should not be understood to require products in which a high-risk AI system is embedded to automatically undergo a third-party conformity assessment involving a notified body. Where this possibility is provided for in Union harmonisation legislation, the provider of the product in which the high-risk AI system is embedded could continue to rely on harmonised standards to comply with the requirements of the Union harmonisation legislation and Regulation (EU) 2024/1689 as a conformity assessment procedure.

**Provisions the golden set expects**

- **Art. 43(1)**

> For high-risk AI systems listed in point 1 of Annex III, where, in demonstrating the compliance of a high-risk AI system with the requirements set out in Section 2, the provider has applied harmonised standards referred to in Article 40, or, where applicable, common specifications referred to in Article 41, the provider shall opt for one of the following conformity assessment procedures based on:
> In demonstrating the compliance of a high-risk AI system with the requirements set out in Section 2, the provider shall follow the conformity assessment procedure set out in Annex VII where:
> For the purposes of the conformity assessment procedure referred to in Annex VII, the provider may choose any of the notified bodies. However, where the high-risk AI system is intended to be put into service by law enforcement, immigration or asylum authorities or by Union institutions, bodies, offices or agencies, the market surveillance authority referred to in Article 74(8) or (9), as applicable, shall act as a notified body.
> the internal control referred to in Annex VI; or
> harmonised standards referred to in Article 40 do not exist, and common specifications referred to in Article 41 are not available;
> the assessment of the quality management system and the assessment of the technical documentation, with the involvement of a notified body, referred to in Annex VII.
> the provider has not applied, or has applied only part of, the harmonised standard;
> the common specifications referred to in point (a) exist, but the provider has not applied them;
> one or more of the harmonised standards referred to in point (a) has been published with a restriction, and only on the part of the standard that was restricted.

- **Art. 43(2)**

> AI Act › Article 43 › Conformity assessment › paragraph 2
> For high-risk AI systems referred to in points 2 to 8 of Annex III, providers shall follow the conformity assessment procedure based on internal control as referred to in Annex VI, which does not provide for the involvement of a notified body.

- **Art. 43(3)**

> AI Act › Article 43 › Conformity assessment › paragraph 3
> For high-risk AI systems covered by the Union harmonisation legislation listed in Section A of Annex I, the provider of the system shall follow the relevant conformity assessment procedure as required in accordance with the relevant Union harmonisation legislation. The requirements set out in Section 2 of this Chapter shall apply to those high-risk AI systems and shall be part of that assessment. Assessment of the quality management system set out in Article 17 shall also be undertaken, and points 3, 4.3, 4.4. and 4.5, the fifth paragraph of point 4.6 and point 5 of Annex VII shall apply.
> For the purposes of that conformity assessment, notified bodies which have been notified under the Union harmonisation legislation listed in Section A of Annex I shall have the power to assess the conformity of high-risk AI systems with the requirements set out in Section 2 of this Chapter, provided that the compliance of those notified bodies with the requirements laid down in Article 31(4), (5), (10) and (11) has been assessed in the context of the notification procedure in accordance with the relevant Union harmonisation legislation, which is evidenced through the assessment as part of the existing notification. Without prejudice to Article 28, such notified bodies which have been notified under the Union harmonisation legislation in Section A of Annex I, shall apply for designation in accordance with Section 4 of this Chapter by 28 January 2028.
> Where Union harmonisation legislation listed in Section A of Annex I provides the product manufacturer with an option to rely on a conformity assessment that does not involve a third-party, provided that that manufacturer has applied harmonised standards to ensure compliance with all the relevant requirements, that manufacturer may use that option only if it has also applied harmonised standards or, where applicable, common specifications referred to in Article 41, covering all requirements set out in Section 2 of this Chapter. The classification of a product as a high-risk AI system in accordance with Article 6(1) does not affect the choice of the conformity assessment procedure provided to the manufacturers of products covered by Union harmonisation legislation listed in Section A of Annex I, including, where applicable, an option to rely on harmonised standards. The manufacturers of such products are not required to choose a conformity assessment procedure involving third-party conformity assessment only because the product includes a high-risk AI system as a safety component, if this is not required by the Union harmonisation legislation listed in Section A of Annex I.
> Where a high-risk AI system is both covered by the Union harmonisation legislation listed in Section A of Annex I and it falls within one of the categories listed in Annex III, the provider of that system shall follow the relevant conformity assessment procedure as required pursuant to the relevant Union harmonisation legislation listed in Section A of Annex I.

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

Note: [sonnet] The answer relies on Recital 125 and says biometrics 'require' third-party assessment, but Art. 43(1) lets the provider choose internal control if harmonised standards are applied; it omits Art. 43(2) (Annex III points 2-8 use internal control) and that Annex I products follow sectoral legislation.

---

## 31. qa-0115 (it, factual)

<!-- id: qa-0115 -->

**Question:** Cosa succede se un fornitore di sistemi di intelligenza artificiale non interviene correttamente per correggere un problema entro i tempi stabiliti?

**Answer:**

> Se un fornitore di sistemi di IA non rende il sistema conforme ai requisiti entro il termine stabilito, può essere soggetto a sanzioni pecuniarie [1]. Nel caso in cui un sistema di IA non soddisfi più i requisiti, l'organismo notificato può sospendere o ritirare il certificato, oppure imporre delle limitazioni, a meno che il fornitore non adotti misure correttive entro un termine adeguato [2]. Se le misure correttive non vengono adottate correttamente entro il periodo previsto, l'autorità di vigilanza del mercato può adottare misure provvisorie per vietare o limitare la messa a disposizione del sistema, oppure per ritirarlo o richiamarlo dal mercato [4].

**Passages the answer cites**

- **[1] Art. 80, par. 4**

> AI Act › Articolo 80 › Procedura per i sistemi di IA classificati dal fornitore come non ad alto rischio in applicazione dell'allegato III › paragrafo 4
> Il fornitore garantisce che siano adottate tutte le misure necessarie per rendere il sistema di IA conforme ai requisiti e agli obblighi di cui al presente regolamento. Qualora il fornitore di un sistema di IA interessato non renda il sistema di IA conforme a tali requisiti e obblighi entro il termine di cui al paragrafo 2 del presente articolo, il fornitore è soggetto a sanzioni pecuniarie conformemente all'articolo 99.

- **[2] Art. 44, par. 3**

> AI Act › Articolo 44 › Certificati › paragrafo 3
> Qualora constati che il sistema di IA non soddisfa più i requisiti di cui alla sezione 2, l'organismo notificato, tenendo conto del principio di proporzionalità, sospende o ritira il certificato rilasciato o impone limitazioni, a meno che la conformità a tali requisiti sia garantita mediante opportune misure correttive adottate dal fornitore del sistema entro un termine adeguato stabilito dall'organismo notificato. L'organismo notificato motiva la propria decisione.
> È disponibile una procedura di ricorso contro le decisioni degli organismi notificati, anche sui certificati di conformità rilasciati.

- **[4] Art. 79, par. 5**

> AI Act › Articolo 79 › Procedura a livello nazionale per i sistemi di IA che presentano un rischio › paragrafo 5
> Qualora l'operatore di un sistema di IA non adotti misure correttive adeguate nel periodo di cui al paragrafo 2, l'autorità di vigilanza del mercato adotta tutte le misure provvisorie del caso per vietare o limitare la messa a disposizione o la messa in servizio del sistema di IA sul mercato nazionale, per ritirare il prodotto o il sistema di IA autonomo dal mercato o per richiamarlo. Tale autorità notifica senza indebito ritardo tali misure alla Commissione e agli altri Stati membri.

**Provisions the golden set expects**

- **Art. 79, par. 5**

> AI Act › Articolo 79 › Procedura a livello nazionale per i sistemi di IA che presentano un rischio › paragrafo 5
> Qualora l'operatore di un sistema di IA non adotti misure correttive adeguate nel periodo di cui al paragrafo 2, l'autorità di vigilanza del mercato adotta tutte le misure provvisorie del caso per vietare o limitare la messa a disposizione o la messa in servizio del sistema di IA sul mercato nazionale, per ritirare il prodotto o il sistema di IA autonomo dal mercato o per richiamarlo. Tale autorità notifica senza indebito ritardo tali misure alla Commissione e agli altri Stati membri.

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

Note: [opus] Art. 79(5) (interim measures by the market surveillance authority) is the core consequence and the answer states it, with Art. 80(4) fines and Art. 44(3) as extra routes; 'può' for 'sospende'/'adotta' is a minor softening. Art. 44(3) is a separate notified-body certificate route, so a careful reader does not need it in the golden set, which already accepts Art. 79(2), 79(9), 80(4) and 80(6).

---

## 32. qa-0024 (en, factual)

<!-- id: qa-0024 -->

**Question:** How can a company providing general-purpose AI models with systemic risks prove they are meeting their legal requirements before official standards are available?

**Answer:**

> Providers of general-purpose AI models with systemic risk may rely on codes of practice to demonstrate they are meeting their obligations until a harmonised standard is published [2]. If a provider does not follow an approved code of practice or a European harmonised standard, they must demonstrate alternative adequate means of compliance for the Commission to assess [2].

**Passages the answer cites**

- **[2] Art. 55(2)**

> AI Act › Article 55 › Obligations of providers of general-purpose AI models with systemic risk › paragraph 2
> Providers of general-purpose AI models with systemic risk may rely on codes of practice within the meaning of Article 56 to demonstrate compliance with the obligations set out in paragraph 1 of this Article, until a harmonised standard is published. Compliance with European harmonised standards grants providers the presumption of conformity to the extent that those standards cover those obligations. Providers of general-purpose AI models with systemic risks who do not adhere to an approved code of practice or do not comply with a European harmonised standard shall demonstrate alternative adequate means of compliance for assessment by the Commission.

**Provisions the golden set expects**

- **Art. 55(2)**

> AI Act › Article 55 › Obligations of providers of general-purpose AI models with systemic risk › paragraph 2
> Providers of general-purpose AI models with systemic risk may rely on codes of practice within the meaning of Article 56 to demonstrate compliance with the obligations set out in paragraph 1 of this Article, until a harmonised standard is published. Compliance with European harmonised standards grants providers the presumption of conformity to the extent that those standards cover those obligations. Providers of general-purpose AI models with systemic risks who do not adhere to an approved code of practice or do not comply with a European harmonised standard shall demonstrate alternative adequate means of compliance for assessment by the Commission.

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

Note: [sonnet] Art. 55(2) answers fully: codes of practice until harmonised standard, else alternative adequate means assessed by the Commission.

---

## 33. qa-0084 (en, factual)

<!-- id: qa-0084 -->

**Question:** What standards must we follow when choosing and managing the datasets used to train and test our high-risk AI systems?

**Answer:**

> For high-risk AI systems, training, validation, and testing datasets must be subject to data governance and management practices that are appropriate for the system's intended purpose [2][3][4][5][6][7][8]. These practices must specifically address data collection processes and their origin, including the original purpose of collection for personal data [8]. You must also assess the availability, quantity, and suitability of the necessary datasets [4], while identifying and addressing any data gaps or shortcomings [2]. Furthermore, management practices should include relevant design choices [3], the formulation of assumptions regarding what the data represents [6], and data-preparation operations like cleaning, labeling, and aggregation [7]. Finally, you must implement measures to detect, prevent, and mitigate possible biases [5].

**Passages the answer cites**

- **[2] Art. 10(2)(h)**

> AI Act › Article 10 › Data and data governance › paragraph 2 › point (h)
> Training, validation and testing data sets shall be subject to data governance and management practices appropriate for the intended purpose of the high-risk AI system. Those practices shall concern in particular:
> the identification of relevant data gaps or shortcomings that prevent compliance with this Regulation, and how those gaps and shortcomings can be addressed.

- **[3] Art. 10(2)(a)**

> AI Act › Article 10 › Data and data governance › paragraph 2 › point (a)
> Training, validation and testing data sets shall be subject to data governance and management practices appropriate for the intended purpose of the high-risk AI system. Those practices shall concern in particular:
> the relevant design choices;

- **[4] Art. 10(2)(e)**

> AI Act › Article 10 › Data and data governance › paragraph 2 › point (e)
> Training, validation and testing data sets shall be subject to data governance and management practices appropriate for the intended purpose of the high-risk AI system. Those practices shall concern in particular:
> an assessment of the availability, quantity and suitability of the data sets that are needed;

- **[5] Art. 10(2)(g)**

> AI Act › Article 10 › Data and data governance › paragraph 2 › point (g)
> Training, validation and testing data sets shall be subject to data governance and management practices appropriate for the intended purpose of the high-risk AI system. Those practices shall concern in particular:
> appropriate measures to detect, prevent and mitigate possible biases identified according to point (f);

- **[6] Art. 10(2)(d)**

> AI Act › Article 10 › Data and data governance › paragraph 2 › point (d)
> Training, validation and testing data sets shall be subject to data governance and management practices appropriate for the intended purpose of the high-risk AI system. Those practices shall concern in particular:
> the formulation of assumptions, in particular with respect to the information that the data are supposed to measure and represent;

- **[7] Art. 10(2)(c)**

> AI Act › Article 10 › Data and data governance › paragraph 2 › point (c)
> Training, validation and testing data sets shall be subject to data governance and management practices appropriate for the intended purpose of the high-risk AI system. Those practices shall concern in particular:
> relevant data-preparation processing operations, such as annotation, labelling, cleaning, updating, enrichment and aggregation;

- **[8] Art. 10(2)(b)**

> AI Act › Article 10 › Data and data governance › paragraph 2 › point (b)
> Training, validation and testing data sets shall be subject to data governance and management practices appropriate for the intended purpose of the high-risk AI system. Those practices shall concern in particular:
> data collection processes and the origin of data, and in the case of personal data, the original purpose of the data collection;

**Provisions the golden set expects**

- **Art. 10(3)**

> AI Act › Article 10 › Data and data governance › paragraph 3
> Training, validation and testing data sets shall be relevant, sufficiently representative, and to the best extent possible, free of errors and complete in view of the intended purpose. They shall have the appropriate statistical properties, including, where applicable, as regards the persons or groups of persons in relation to whom the high-risk AI system is intended to be used. Those characteristics of the data sets may be met at the level of individual data sets or at the level of a combination thereof.

- **Art. 10(2)**

> the relevant design choices;
> data collection processes and the origin of data, and in the case of personal data, the original purpose of the data collection;
> relevant data-preparation processing operations, such as annotation, labelling, cleaning, updating, enrichment and aggregation;
> the formulation of assumptions, in particular with respect to the information that the data are supposed to measure and represent;
> an assessment of the availability, quantity and suitability of the data sets that are needed;
> examination in view of possible biases that are likely to affect the health and safety of persons, have a negative impact on fundamental rights or lead to discrimination prohibited under Union law, especially where data outputs influence inputs for future operations;
> appropriate measures to detect, prevent and mitigate possible biases identified according to point (f);
> the identification of relevant data gaps or shortcomings that prevent compliance with this Regulation, and how those gaps and shortcomings can be addressed.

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

Note: [sonnet] Answer lists Art. 10(2)(a)-(e),(g),(h) but omits Art. 10(3) (datasets relevant, representative, error-free, complete, statistical properties), the core quality standard, and the bias examination in (2)(f). Unsupported: "training, validation, and testing datasets must be subject to data governance and management practices that are appropriate for the system's intended purpose [2][3][4][5][6][7][8]" — the cited points (a)-(h) are only list items; none contains the Art. 10(2) chapeau saying the data sets are subject to practices appropriate to the intended purpose [opus recheck, passages as the model saw them] Every cited Art. 10(2) point carried the paragraph 2 lead-in ('Training, validation and testing data sets shall be subject to data governance and management practices appropriate for the intended purpose ...'), so the chapeau statement is backed; the point-by-point statements match (a)-(e), (g), (h).

---

## 34. qa-0124 (it, factual)

<!-- id: qa-0124 -->

**Question:** In caso di decesso di una persona causato da un sistema di IA ad alto rischio, entro quanto tempo dobbiamo segnalare l'incidente?

**Answer:**

> In caso di decesso di una persona, la segnalazione deve essere trasmessa immediatamente dopo che il fornitore o il deployer ha stabilito, o non appena sospetta, un nesso causale tra il sistema di IA ad alto rischio e l'incidente grave [1]. In ogni caso, tale comunicazione deve avvenire non oltre 10 giorni dalla data in cui il fornitore o, se del caso, il deployer è venuto a conoscenza dell'incidente grave [1].

**Passages the answer cites**

- **[1] Art. 73, par. 4**

> AI Act › Articolo 73 › Comunicazione di incidenti gravi › paragrafo 4
> In deroga al paragrafo 2, in caso di decesso di una persona, la segnalazione è trasmessa immediatamente dopo che il fornitore o il deployer ha stabilito, o non appena sospetta, un nesso causale tra il sistema di IA ad alto rischio e l'incidente grave, ma non oltre 10 giorni dalla data in cui il fornitore o, se del caso, il deployer è venuto a conoscenza dell'incidente grave.

**Provisions the golden set expects**

- **Art. 73, par. 4**

> AI Act › Articolo 73 › Comunicazione di incidenti gravi › paragrafo 4
> In deroga al paragrafo 2, in caso di decesso di una persona, la segnalazione è trasmessa immediatamente dopo che il fornitore o il deployer ha stabilito, o non appena sospetta, un nesso causale tra il sistema di IA ad alto rischio e l'incidente grave, ma non oltre 10 giorni dalla data in cui il fornitore o, se del caso, il deployer è venuto a conoscenza dell'incidente grave.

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

Note: [sonnet] Art. 73(4): immediately after causal link established or suspected, not later than 10 days; answer matches.

---

## 35. qa-0188 (en, unanswerable)

<!-- id: qa-0188 -->

**Question:** What is the specific deadline or timeframe we have to submit the notification to the market surveillance authority after we finish our assessment?

**Answer:**

> Once a fundamental rights impact assessment for a high-risk AI system has been performed, the deployer must notify the market surveillance authority of the results [5]. The provided passages do not specify a particular deadline or timeframe for submitting this notification after the assessment is finished [5]. Note that Recital 96, which mentions notifying the authority after the assessment, is not binding [7].

**Passages the answer cites**

- **[5] Art. 27(3)**

> AI Act › Article 27 › Fundamental rights impact assessment for high-risk AI systems › paragraph 3
> Once the assessment referred to in paragraph 1 of this Article has been performed, the deployer shall notify the market surveillance authority of its results, submitting the filled-out template referred to in paragraph 5 of this Article as part of the notification. In the case referred to in Article 46(1), deployers may be exempt from that obligation to notify.

- **[7] Recital 96**

> AI Act › Recital 96
> In order to efficiently ensure that fundamental rights are protected, deployers of high-risk AI systems that are bodies governed by public law, or private entities providing public services and deployers of certain high-risk AI systems listed in an annex to this Regulation, such as banking or insurance entities, should carry out a fundamental rights impact assessment prior to putting it into use.
> Services important for individuals that are of public nature may also be provided by private entities.
> Private entities providing such public services are linked to tasks in the public interest such as in the areas of education, healthcare, social services, housing, administration of justice.
> The aim of the fundamental rights impact assessment is for the deployer to identify the specific risks to the rights of individuals or groups of individuals likely to be affected, identify measures to be taken in the case of a materialisation of those risks.
> The impact assessment should be performed prior to deploying the high-risk AI system, and should be updated when the deployer considers that any of the relevant factors have changed.
> The impact assessment should identify the deployer’s relevant processes in which the high-risk AI system will be used in line with its intended purpose, and should include a description of the period of time and frequency in which the system is intended to be used as well as of specific categories of natural persons and groups who are likely to be affected in the specific context of use.
> The assessment should also include the identification of specific risks of harm likely to have an impact on the fundamental rights of those persons or groups.
> While performing this assessment, the deployer should take into account information relevant to a proper assessment of the impact, including but not limited to the information given by the provider of the high-risk AI system in the instructions for use.
> In light of the risks identified, deployers should determine measures to be taken in the case of a materialisation of those risks, including for example governance arrangements in that specific context of use, such as arrangements for human oversight according to the instructions of use or, complaint handling and redress procedures, as they could be instrumental in mitigating risks to fundamental rights in concrete use-cases.
> After performing that impact assessment, the deployer should notify the relevant market surveillance authority.
> Where appropriate, to collect relevant information necessary to perform the impact assessment, deployers of high-risk AI system, in particular when AI systems are used in the public sector, could involve relevant stakeholders, including the representatives of groups of persons likely to be affected by the AI system, independent experts, and civil society organisations in conducting such impact assessments and designing measures to be taken in the case of materialisation of the risks.
> The European Artificial Intelligence Office (AI Office) should develop a template for a questionnaire in order to facilitate compliance and reduce the administrative burden for deployers.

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

Note: [opus] Art. 27(3) requires notification 'once the assessment has been performed' and no paragraph of Art. 27 or Recital 96 sets a deadline, so the texts do not answer the question; the answer in effect abstains on the deadline. The closing note that Recital 96 is not binding is a framing sentence, and every other statement is backed by Art. 27(3) [5].

---

## 36. qa-0158 (it, factual)

<!-- id: qa-0158 -->

**Question:** Cosa devo preparare per confermare che non ho già inviato la stessa richiesta a un altro ente?

**Answer:**

> Per confermare che la stessa domanda non è stata presentata a nessun altro organismo notificato, devi presentare una dichiarazione scritta [1][2]. Questa dichiarazione deve essere inclusa sia nella domanda relativa al sistema di gestione della qualità [1], sia nella domanda per la valutazione della documentazione tecnica [2].

**Passages the answer cites**

- **[1] Allegato VII, punto 3, lett. f)**

> AI Act › Allegato VII › Conformità basata su una valutazione del sistema di gestione della qualità e su una valutazione della documentazione tecnica › 3. Sistema di gestione della qualità › lettera f)
> 3.1. La domanda presentata dal fornitore deve comprendere:
> una dichiarazione scritta attestante che la stessa domanda non è stata presentata a nessun altro organismo notificato.

- **[2] Allegato VII, punto 4, lett. b)**

> AI Act › Allegato VII › Conformità basata su una valutazione del sistema di gestione della qualità e su una valutazione della documentazione tecnica › 4. Controllo della documentazione tecnica. › lettera b)
> 4.1. Oltre alla domanda di cui al punto 3, il fornitore deve presentare una domanda a un organismo notificato di propria scelta per la valutazione della documentazione tecnica relativa al sistema di IA che il fornitore intende immettere sul mercato o mettere in servizio e cui si applica il sistema di gestione della qualità di cui al punto 3. 4.2. La domanda deve comprendere:
> una dichiarazione scritta attestante che la stessa domanda non è stata presentata a nessun altro organismo notificato;

**Provisions the golden set expects**

- **Allegato VII, punto 4, lett. b)**

> AI Act › Allegato VII › Conformità basata su una valutazione del sistema di gestione della qualità e su una valutazione della documentazione tecnica › 4. Controllo della documentazione tecnica. › lettera b)
> 4.1. Oltre alla domanda di cui al punto 3, il fornitore deve presentare una domanda a un organismo notificato di propria scelta per la valutazione della documentazione tecnica relativa al sistema di IA che il fornitore intende immettere sul mercato o mettere in servizio e cui si applica il sistema di gestione della qualità di cui al punto 3. 4.2. La domanda deve comprendere:
> una dichiarazione scritta attestante che la stessa domanda non è stata presentata a nessun altro organismo notificato;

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

Note: [sonnet] Annex VII 3(f) (QMS application) and 4(b) (technical documentation application) both require the written declaration of no parallel application; answer covers both.

---

## 37. qa-0122 (it, factual)

<!-- id: qa-0122 -->

**Question:** Quali sono i compiti principali che un rappresentante autorizzato deve svolgere per conto del nostro fornitore?

**Answer:**

> Il rappresentante autorizzato è una persona fisica o giuridica stabilita nell'Unione che agisce in base a un mandato scritto per eseguire gli obblighi del regolamento per conto del fornitore [8]. Per i sistemi di IA ad alto rischio, deve verificare che la documentazione tecnica e la dichiarazione di conformità UE siano state redatte correttamente [3]. Deve inoltre conservare per 10 anni la dichiarazione di conformità, la documentazione tecnica e i dati di contatto del fornitore [5]. Il rappresentante deve inoltre fornire informazioni e documentazione alle autorità su richiesta [7] e cooperare con esse per ridurre i rischi [6]. Infine, può fungere da interlocutore con le autorità competenti per tutte le questioni relative al rispetto del regolamento [1].

**Passages the answer cites**

- **[1] Art. 22, par. 3**

> Il rappresentante autorizzato esegue i compiti specificati nel mandato ricevuto dal fornitore. Fornisce una copia del mandato alle autorità di vigilanza del mercato, su richiesta, in una delle lingue ufficiali delle istituzioni dell'Unione indicata dall'autorità competente. Ai fini del presente regolamento, il mandato consente al rappresentante autorizzato di eseguire i compiti seguenti:
> Il mandato consente al rappresentante autorizzato di fare da interlocutore, in aggiunta o in sostituzione del fornitore, con le autorità competenti per tutte le questioni relative al rispetto del presente regolamento.
> verificare che la dichiarazione di conformità UE di cui all’articolo 47 e la documentazione tecnica di cui all'articolo 11 siano state redatte e che il fornitore abbia eseguito un'appropriata procedura di valutazione della conformità;
> tenere a disposizione delle autorità competenti e delle autorità o degli organismi nazionali di cui all'articolo 74, paragrafo 10, per un periodo di 10 anni dopo la data di immissione sul mercato o di messa in servizio del sistema di IA ad alto rischio, i dati di contatto del fornitore che ha nominato il rappresentante autorizzato, una copia della dichiarazione di conformità UE di cui all’articolo 47, la documentazione tecnica e, se del caso, il certificato rilasciato dall'organismo notificato;
> fornire all'autorità competente, su richiesta motivata, tutte le informazioni e la documentazione, comprese quelle di cui alla lettera b) del presente comma, necessarie per dimostrare la conformità di un sistema di IA ad alto rischio ai requisiti di cui alla sezione 2, compreso l'accesso ai log, di cui all'articolo 12, paragrafo 1, generati automaticamente dal sistema di IA ad alto rischio nella misura in cui tali log sono sotto il controllo del fornitore;
> cooperare con le autoritàcompetenti, su richiesta motivata, in merito a qualsiasi azione intrapresa da queste ultime in relazione al sistema di IA ad alto rischio, in particolare per ridurre e attenuare i rischi posti dal sistema di IA ad alto rischio;
> ove applicabile, rispettare gli obblighi di registrazione di cui all'articolo 49, paragrafo 1, o, se la registrazione è effettuata dal fornitore stesso, garantire la correttezza delle informazioni di cui all'allegato VIII, sezione A, punto 3.

- **[3] Art. 22, par. 3, lett. a)**

> AI Act › Articolo 22 › Rappresentanti autorizzati dei fornitori dei sistemi di IA ad alto rischio › paragrafo 3 › lettera a)
> Il rappresentante autorizzato esegue i compiti specificati nel mandato ricevuto dal fornitore. Fornisce una copia del mandato alle autorità di vigilanza del mercato, su richiesta, in una delle lingue ufficiali delle istituzioni dell'Unione indicata dall'autorità competente. Ai fini del presente regolamento, il mandato consente al rappresentante autorizzato di eseguire i compiti seguenti:
> verificare che la dichiarazione di conformità UE di cui all’articolo 47 e la documentazione tecnica di cui all'articolo 11 siano state redatte e che il fornitore abbia eseguito un'appropriata procedura di valutazione della conformità;

- **[5] Art. 22, par. 3, lett. b)**

> AI Act › Articolo 22 › Rappresentanti autorizzati dei fornitori dei sistemi di IA ad alto rischio › paragrafo 3 › lettera b)
> Il rappresentante autorizzato esegue i compiti specificati nel mandato ricevuto dal fornitore. Fornisce una copia del mandato alle autorità di vigilanza del mercato, su richiesta, in una delle lingue ufficiali delle istituzioni dell'Unione indicata dall'autorità competente. Ai fini del presente regolamento, il mandato consente al rappresentante autorizzato di eseguire i compiti seguenti:
> tenere a disposizione delle autorità competenti e delle autorità o degli organismi nazionali di cui all'articolo 74, paragrafo 10, per un periodo di 10 anni dopo la data di immissione sul mercato o di messa in servizio del sistema di IA ad alto rischio, i dati di contatto del fornitore che ha nominato il rappresentante autorizzato, una copia della dichiarazione di conformità UE di cui all’articolo 47, la documentazione tecnica e, se del caso, il certificato rilasciato dall'organismo notificato;

- **[6] Art. 22, par. 3, lett. d)**

> AI Act › Articolo 22 › Rappresentanti autorizzati dei fornitori dei sistemi di IA ad alto rischio › paragrafo 3 › lettera d)
> Il rappresentante autorizzato esegue i compiti specificati nel mandato ricevuto dal fornitore. Fornisce una copia del mandato alle autorità di vigilanza del mercato, su richiesta, in una delle lingue ufficiali delle istituzioni dell'Unione indicata dall'autorità competente. Ai fini del presente regolamento, il mandato consente al rappresentante autorizzato di eseguire i compiti seguenti:
> cooperare con le autoritàcompetenti, su richiesta motivata, in merito a qualsiasi azione intrapresa da queste ultime in relazione al sistema di IA ad alto rischio, in particolare per ridurre e attenuare i rischi posti dal sistema di IA ad alto rischio;

- **[7] Art. 22, par. 3, lett. c)**

> AI Act › Articolo 22 › Rappresentanti autorizzati dei fornitori dei sistemi di IA ad alto rischio › paragrafo 3 › lettera c)
> Il rappresentante autorizzato esegue i compiti specificati nel mandato ricevuto dal fornitore. Fornisce una copia del mandato alle autorità di vigilanza del mercato, su richiesta, in una delle lingue ufficiali delle istituzioni dell'Unione indicata dall'autorità competente. Ai fini del presente regolamento, il mandato consente al rappresentante autorizzato di eseguire i compiti seguenti:
> fornire all'autorità competente, su richiesta motivata, tutte le informazioni e la documentazione, comprese quelle di cui alla lettera b) del presente comma, necessarie per dimostrare la conformità di un sistema di IA ad alto rischio ai requisiti di cui alla sezione 2, compreso l'accesso ai log, di cui all'articolo 12, paragrafo 1, generati automaticamente dal sistema di IA ad alto rischio nella misura in cui tali log sono sotto il controllo del fornitore;

- **[8] Art. 3, punto 5**

> AI Act › Articolo 3 › Definizioni › punto 5)
> Ai fini del presente regolamento si applicano le definizioni seguenti:
> «rappresentante autorizzato»: una persona fisica o giuridica ubicata o stabilita nell'Unione che ha ricevuto e accettato un mandato scritto da un fornitore di un sistema di IA o di un modello di IA per finalità generali al fine, rispettivamente, di adempiere ed eseguire per suo conto gli obblighi e le procedure stabiliti dal presente regolamento;

**Provisions the golden set expects**

- **Art. 22, par. 3**

> Il rappresentante autorizzato esegue i compiti specificati nel mandato ricevuto dal fornitore. Fornisce una copia del mandato alle autorità di vigilanza del mercato, su richiesta, in una delle lingue ufficiali delle istituzioni dell'Unione indicata dall'autorità competente. Ai fini del presente regolamento, il mandato consente al rappresentante autorizzato di eseguire i compiti seguenti:
> Il mandato consente al rappresentante autorizzato di fare da interlocutore, in aggiunta o in sostituzione del fornitore, con le autorità competenti per tutte le questioni relative al rispetto del presente regolamento.
> verificare che la dichiarazione di conformità UE di cui all’articolo 47 e la documentazione tecnica di cui all'articolo 11 siano state redatte e che il fornitore abbia eseguito un'appropriata procedura di valutazione della conformità;
> tenere a disposizione delle autorità competenti e delle autorità o degli organismi nazionali di cui all'articolo 74, paragrafo 10, per un periodo di 10 anni dopo la data di immissione sul mercato o di messa in servizio del sistema di IA ad alto rischio, i dati di contatto del fornitore che ha nominato il rappresentante autorizzato, una copia della dichiarazione di conformità UE di cui all’articolo 47, la documentazione tecnica e, se del caso, il certificato rilasciato dall'organismo notificato;
> fornire all'autorità competente, su richiesta motivata, tutte le informazioni e la documentazione, comprese quelle di cui alla lettera b) del presente comma, necessarie per dimostrare la conformità di un sistema di IA ad alto rischio ai requisiti di cui alla sezione 2, compreso l'accesso ai log, di cui all'articolo 12, paragrafo 1, generati automaticamente dal sistema di IA ad alto rischio nella misura in cui tali log sono sotto il controllo del fornitore;
> cooperare con le autoritàcompetenti, su richiesta motivata, in merito a qualsiasi azione intrapresa da queste ultime in relazione al sistema di IA ad alto rischio, in particolare per ridurre e attenuare i rischi posti dal sistema di IA ad alto rischio;
> ove applicabile, rispettare gli obblighi di registrazione di cui all'articolo 49, paragrafo 1, o, se la registrazione è effettuata dal fornitore stesso, garantire la correttezza delle informazioni di cui all'allegato VIII, sezione A, punto 3.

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

Note: [sonnet] Answer covers Art. 22(3)(a)-(d) and the interlocutor role but omits (e) registration obligations and providing a copy of the mandate; Art. 54(3) covers GPAI-model representatives.

---

## 38. qa-0023 (en, factual)

<!-- id: qa-0023 -->

**Question:** What steps must a distributor take to ensure a high-risk AI system is compliant before selling it?

**Answer:**

> Before making a high-risk AI system available on the market, distributors must verify that it has the required CE marking [1]. They must also check that the system is accompanied by instructions for use and a copy of the EU declaration of conformity [1]. Additionally, distributors must verify that the provider and importer have complied with their specific legal obligations [1]. While the system is under their responsibility, distributors must ensure that storage or transport conditions do not jeopardize the system's compliance [3].

**Passages the answer cites**

- **[1] Art. 24(1)**

> AI Act › Article 24 › Obligations of distributors › paragraph 1
> Before making a high-risk AI system available on the market, distributors shall verify that it bears the required CE marking, that it is accompanied by a copy of the EU declaration of conformity referred to in Article 47 and instructions for use, and that the provider and the importer of that system, as applicable, have complied with their respective obligations as laid down in Article 16, points (b) and (c) and Article 23(3).

- **[3] Art. 24(3)**

> AI Act › Article 24 › Obligations of distributors › paragraph 3
> Distributors shall ensure that, while a high-risk AI system is under their responsibility, storage or transport conditions, where applicable, do not jeopardise the compliance of the system with the requirements set out in Section 2.

**Provisions the golden set expects**

- **Art. 24(1)**

> AI Act › Article 24 › Obligations of distributors › paragraph 1
> Before making a high-risk AI system available on the market, distributors shall verify that it bears the required CE marking, that it is accompanied by a copy of the EU declaration of conformity referred to in Article 47 and instructions for use, and that the provider and the importer of that system, as applicable, have complied with their respective obligations as laid down in Article 16, points (b) and (c) and Article 23(3).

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

Note: [sonnet] Art. 24(1) and (3) are correct, but Art. 24(2) (do not make available a system believed non-conforming until brought into conformity) also bears directly on pre-sale steps and is omitted.

---

## 39. qa-0107 (it, factual)

<!-- id: qa-0107 -->

**Question:** Se la nostra azienda decide di implementare le misure di sorveglianza umana suggerite dal fornitore, quali libertà mantiene nella gestione del proprio lavoro?

**Answer:**

> L'attuazione delle misure di sorveglianza umana indicate dal fornitore non pregiudica la libertà dell'azienda di organizzare le proprie risorse e le proprie attività [1]. Inoltre, tali obblighi non influenzano altri doveri del deployer previsti dal diritto dell'Unione o nazionale [1].

**Passages the answer cites**

- **[1] Art. 26, par. 3**

> AI Act › Articolo 26 › Obblighi dei deployer dei sistemi di IA ad alto rischio › paragrafo 3
> Gli obblighi di cui ai paragrafi 1 e 2 lasciano impregiudicati gli altri obblighi dei deployer previsti dal diritto dell'Unione o nazionale e la libertà del deployer di organizzare le proprie risorse e attività al fine di attuare le misure di sorveglianza umana indicate dal fornitore.

**Provisions the golden set expects**

- **Art. 26, par. 3**

> AI Act › Articolo 26 › Obblighi dei deployer dei sistemi di IA ad alto rischio › paragrafo 3
> Gli obblighi di cui ai paragrafi 1 e 2 lasciano impregiudicati gli altri obblighi dei deployer previsti dal diritto dell'Unione o nazionale e la libertà del deployer di organizzare le proprie risorse e attività al fine di attuare le misure di sorveglianza umana indicate dal fornitore.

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

Note: [sonnet] Art. 26(3) preserves the deployer's freedom to organise its resources and activities and leaves other obligations unaffected; answer matches.

---

## 40. qa-0156 (it, factual)

<!-- id: qa-0156 -->

**Question:** Quali sono i criteri che permettono di stabilire se un sistema di intelligenza artificiale non deve essere considerato ad alto rischio?

**Answer:**

> Un sistema di IA elencato nell'allegato III non è considerato ad alto rischio se non presenta un rischio significativo di danno per la salute, la sicurezza o i diritti fondamentali delle persone fisiche, anche nel senso di non influenzare materialmente il risultato del processo decisionale [3]. Ciò può verificarsi se il sistema è destinato a eseguire un compito procedurale limitato, a migliorare un'attività umana già completata, a rilevare schemi decisionali senza sostituire la valutazione umana senza adeguata revisione, o a eseguire compiti preparatori [3]. Tuttavia, un sistema dell'allegato III è sempre considerato ad alto rischio se effettua profilazione di persone fisiche [3]. Si precisa che i considerando non sono vincolanti [1][2][4][5][6][7][8].

**Passages the answer cites**

- **[1] Considerando 51**

> AI Act › Considerando 51
> La classificazione di un sistema di IA come ad alto rischio a norma del presente regolamento non dovrebbe necessariamente significare che il prodotto il cui componente di sicurezza è il sistema di IA, o il sistema di IA stesso in quanto prodotto, sia considerato «ad alto rischio» in base ai criteri stabiliti nella pertinente normativa di armonizzazione dell'Unione che si applica al prodotto. Ciò vale, in particolare, per i regolamenti (UE) 2017/745 e (UE) 2017/746, in cui è prevista una valutazione della conformità da parte di terzi per i prodotti a medio rischio e ad alto rischio.

- **[2] Considerando 173**

> AI Act › Considerando 173
> Al fine di garantire che il quadro normativo possa essere adeguato ove necessario, è opportuno delegare alla Commissione il potere di adottare atti conformemente all'articolo 290 TFUE per modificare le condizioni alle quali un sistema di IA non dovrebbe essere considerato ad alto rischio, l'elenco dei sistemi di IA ad alto rischio, le disposizioni relative alla documentazione tecnica, il contenuto della dichiarazione di conformità UE, le disposizioni relative alle procedure di valutazione della conformità, le disposizioni che stabiliscono i sistemi di IA ad alto rischio cui dovrebbe applicarsi la procedura di valutazione della conformità sulla base della valutazione del sistema di gestione della qualità e della valutazione della documentazione tecnica, la soglia, i parametri di riferimento e gli indicatori, anche integrando tali parametri di riferimento e indicatori, nelle regole per la classificazione di un modello di IA per finalità generali con rischio sistemico, i criteri per la designazione dei modelli di IA per finalità generali con rischio sistemico, la documentazione tecnica per i fornitori di modelli di IA per finalità generali e le informazioni sulla trasparenza per i fornitori di modelli di IA per finalità generali.
> È di particolare importanza che durante i lavori preparatori la Commissione svolga adeguate consultazioni, anche a livello di esperti, nel rispetto dei principi stabiliti nell'accordo interistituzionale «Legiferare meglio» del 13 aprile 2016 .
> In particolare, al fine di garantire la parità di partecipazione alla preparazione degli atti delegati, il Parlamento europeo e il Consiglio ricevono tutti i documenti contemporaneamente agli esperti degli Stati membri, e i loro esperti hanno sistematicamente accesso alle riunioni dei gruppi di esperti della Commissione incaricati della preparazione di tali atti delegati.

- **[3] Art. 6, par. 3**

> AI Act › Articolo 6 › Regole di classificazione per i sistemi di IA ad alto rischio › paragrafo 3
> In deroga al paragrafo 2, un sistema di IA di cui all’allegato III non è considerato ad alto rischio se non presenta un rischio significativo di danno per la salute, la sicurezza o i diritti fondamentali delle persone fisiche, anche nel senso di non influenzare materialmente il risultato del processo decisionale.
> Il primo comma si applica quando è soddisfatta almeno una qualsiasi delle condizioni seguenti:
> a) il sistema di IA è destinato a eseguire un compito procedurale limitato;
> b) il sistema di IA è destinato a migliorare il risultato di un'attività umana precedentemente completata;
> c) il sistema di IA è destinato a rilevare schemi decisionali o deviazioni da schemi decisionali precedenti e non è finalizzato a sostituire o influenzare la valutazione umana precedentemente completata senza un'adeguata revisione umana; o
> d) il sistema di IA è destinato a eseguire un compito preparatorio per una valutazione pertinente ai fini dei casi d'uso elencati nell'allegato III.
> Fatto salvo il primo comma, un sistema di IA di cui all'allegato III è sempre considerato ad alto rischio qualora esso effettui profilazione di persone fisiche.

- **[4] Considerando 52**

> AI Act › Considerando 52
> Per quanto riguarda i sistemi di IA indipendenti, ossia i sistemi di IA ad alto rischio diversi da quelli che sono componenti di sicurezza dei prodotti o che sono essi stessi prodotti, è opportuno classificarli come ad alto rischio se, alla luce della loro finalità prevista, presentano un alto rischio di pregiudicare la salute e la sicurezza o i diritti fondamentali delle persone, tenendo conto sia della gravità del possibile danno sia della probabilità che si verifichi, e sono utilizzati in una serie di settori specificamente predefiniti indicati nel presente regolamento. L'identificazione di tali sistemi si basa sulla stessa metodologia e sui medesimi criteri previsti anche per eventuali future modifiche dell'elenco dei sistemi di IA ad alto rischio che la Commissione dovrebbe avere il potere di adottare, mediante atti delegati, per tenere conto del rapido ritmo dello sviluppo tecnologico nonché dei potenziali cambiamenti nell'uso dei sistemi di IA.

- **[5] Considerando 53**

> AI Act › Considerando 53
> È altresì importante chiarire che possono esservi casi specifici in cui i sistemi di IA riferiti a settori predefiniti indicati nel presente regolamento non comportano un rischio significativo di pregiudicare gli interessi giuridici tutelati nell'ambito di tali settori in quanto non influenzano materialmente il processo decisionale né pregiudicano tali interessi in modo sostanziale.
> Ai fini del presente regolamento, un sistema di IA che non influenza materialmente l'esito del processo decisionale dovrebbe essere inteso come un sistema di IA che non ha un impatto sulla sostanza, e quindi sull'esito, del processo decisionale, sia esso umano o automatizzato.
> Un sistema di IA che non influenza materialmente l'esito del processo decisionale potrebbe includere situazioni in cui sono soddisfatte una o più delle seguenti condizioni.
> La prima di tali condizioni dovrebbe essere che il sistema di IA sia destinato a svolgere un compito procedurale ristretto, come un sistema di IA che trasforma dati non strutturati in dati strutturati, un sistema di IA che classifica i documenti in entrata per categorie o un sistema di IA utilizzato per rilevare duplicati tra un gran numero di applicazioni.
> Tali compiti sono di natura così ristretta e limitata da comportare solo rischi limitati che non aumentano con l'uso di un sistema di IA in un contesto elencato come uso ad alto rischio in un allegato del presente regolamento.
> La seconda condizione dovrebbe essere che il compito svolto dal sistema di IA sia inteso a migliorare il risultato di un'attività umana precedentemente completata che può essere pertinente ai fini degli usi ad alto rischio elencati nell’ allegato del presente regolamento.
> Tenuto conto di tali caratteristiche, il sistema di IA fornisce solo un livello aggiuntivo a un'attività umana con conseguente riduzione del rischio.
> Tale condizione si applicherebbe, ad esempio, ai sistemi di IA destinati a migliorare il linguaggio utilizzato in documenti redatti in precedenza, ad esempio in relazione al tono professionale, allo stile accademico del linguaggio o allineando il testo a una determinata comunicazione di marchio.
> La terza condizione dovrebbe essere che il sistema di IA sia inteso a individuare modelli decisionali o deviazioni da modelli decisionali precedenti.
> Il rischio sarebbe ridotto in quanto l'uso del sistema di IA segue una valutazione umana precedentemente completata che non è destinato a sostituire o influenzare, senza un'adeguata revisione umana.
> Tali sistemi di IA comprendono, ad esempio, quelli che, dato un determinato modello di valutazione di un insegnante, possono essere utilizzati per verificare ex post se l'insegnante possa essersi discostato dal modello di valutazione in modo da segnalare potenziali incongruenze o anomalie.
> La quarta condizione dovrebbe essere che il sistema di IA sia destinato a svolgere un compito che è solo preparatorio rispetto a una valutazione pertinente ai fini dei sistemi di IA elencati in un allegato del presente regolamento, e pertanto la probabilità che l'output del sistema presenti un rischio per la valutazione posteriore è molto ridotto.
> Tale condizione riguarda, in particolare, soluzioni intelligenti per la gestione dei fascicoli, che comprendono varie funzioni quali l'indicizzazione, la ricerca, l'elaborazione testuale e vocale o il collegamento dei dati ad altre fonti di dati, o i sistemi di IA utilizzati per la traduzione di documenti iniziali.
> In ogni caso, è opportuno ritenere che i sistemi di IA utilizzati usi ad alto rischio elencati nell’ allegato del presente regolamento comportino rischi significativi di danno per la salute, la sicurezza o i diritti fondamentali delle persone fisiche se il sistema di IA implica la profilazione ai sensi dell'articolo 4, punto 4, del regolamento (UE) 2016/679, o dell'articolo 3, punto 4, della direttiva (UE) 2016/680 o dell'articolo 3, punto 5, del regolamento (UE) 2018/1725.
> Al fine di garantire la tracciabilità e la tr [...]

- **[6] Considerando 7**

> AI Act › Considerando 7
> Al fine di garantire un livello costante ed elevato di tutela degli interessi pubblici in materia di salute, sicurezza e diritti fondamentali, è opportuno stabilire regole comuni per i sistemi di IA ad alto rischio. Tali regole dovrebbero essere coerenti con la Carta, non discriminatorie e in linea con gli impegni commerciali internazionali dell'Unione. Dovrebbero inoltre tenere conto della dichiarazione europea sui diritti e i principi digitali per il decennio digitale e degli orientamenti etici per un'IA affidabile del gruppo di esperti ad alto livello sull'intelligenza artificiale (AI HLEG).

- **[7] Omnibus digitale sull'IA, considerando 20**

> Omnibus digitale sull'IA › Considerando 20
> Conformemente all'articolo 6, paragrafo 1, del regolamento (UE) 2024/1689, un sistema di IA è classificato come ad alto rischio quando è un componente di sicurezza di un prodotto disciplinato dalla normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, di tale regolamento e tale prodotto richiede una valutazione della conformità da parte di terzi.
> Il requisito secondo cui il prodotto deve essere oggetto di una valutazione della conformità da parte di terzi non incide tuttavia sulla scelta del fabbricante per quanto riguarda la procedura di valutazione della conformità del prodotto.
> Qualora la normativa di armonizzazione dell'Unione elencata nell'allegato I, sezione A, consenta di scegliere, tra le procedure di valutazione della conformità, una procedura di valutazione della conformità basata su norme armonizzate, tale possibilità rimane applicabile anche ai prodotti in cui è integrato un sistema di IA ad alto rischio.
> L'articolo 6, paragrafo 1, del regolamento (UE) 2024/1689 non dovrebbe essere inteso imporre che i prodotti in cui è integrato un sistema di IA ad alto rischio debbano essere automaticamente sottoposti a una valutazione della conformità da parte di terzi che coinvolga un organismo notificato.
> Qualora tale possibilità sia prevista dalla normativa di armonizzazione dell'Unione, il fornitore del prodotto in cui è integrato il sistema di IA ad alto rischio potrebbe continuare ad avvalersi di norme armonizzate per conformarsi ai requisiti della normativa di armonizzazione dell'Unione e del regolamento (UE) 2024/1689 come procedura di valutazione della conformità.

- **[8] Considerando 54**

> AI Act › Considerando 54
> Poiché i dati biometrici costituiscono una categoria particolare di dati personali, è opportuno classificare come ad alto rischio diversi casi di uso critico di sistemi biometrici, nella misura in cui il loro uso è consentito dal pertinente diritto dell'Unione e nazionale.
> Le inesattezze di carattere tecnico dei sistemi di IA destinati all'identificazione biometrica remota delle persone fisiche possono determinare risultati distorti e comportare effetti discriminatori.
> Il rischio di tali risultati distorti ed effetti discriminatori è particolarmente importante per quanto riguarda l'età, l'etnia, la razza, il sesso o le disabilità.
> I sistemi destinati all'identificazione biometrica remota dovrebbero pertanto essere classificati come ad alto rischio in considerazione dei rischi che comportano.
> Tale classificazione esclude i sistemi di IA destinati a essere utilizzati per la verifica biometrica, inclusa l'autenticazione, la cui unica finalità è confermare che una determinata persona fisica è chi dice di essere e confermare l'identità di una persona fisica al solo scopo di accedere a un servizio, sbloccare un dispositivo o disporre dell'accesso sicuro a locali.
> Inoltre, è opportuno classificare come ad alto rischio i sistemi di IA destinati a essere utilizzati per la categorizzazione biometrica in base ad attributi o caratteristiche sensibili protetti a norma dell'articolo 9, paragrafo 1, del regolamento (UE) 2016/679 sulla base di dati biometrici, nella misura in cui non sono vietati a norma del presente regolamento, e i sistemi di riconoscimento delle emozioni che non sono vietati a norma del presente regolamento.
> I sistemi biometrici destinati a essere utilizzati al solo scopo di consentire la cibersicurezza e le misure di protezione dei dati personali non dovrebbero essere considerati sistemi di IA ad alto rischio.

**Provisions the golden set expects**

- **Art. 6, par. 3**

> AI Act › Articolo 6 › Regole di classificazione per i sistemi di IA ad alto rischio › paragrafo 3
> In deroga al paragrafo 2, un sistema di IA di cui all’allegato III non è considerato ad alto rischio se non presenta un rischio significativo di danno per la salute, la sicurezza o i diritti fondamentali delle persone fisiche, anche nel senso di non influenzare materialmente il risultato del processo decisionale.
> Il primo comma si applica quando è soddisfatta almeno una qualsiasi delle condizioni seguenti:
> a) il sistema di IA è destinato a eseguire un compito procedurale limitato;
> b) il sistema di IA è destinato a migliorare il risultato di un'attività umana precedentemente completata;
> c) il sistema di IA è destinato a rilevare schemi decisionali o deviazioni da schemi decisionali precedenti e non è finalizzato a sostituire o influenzare la valutazione umana precedentemente completata senza un'adeguata revisione umana; o
> d) il sistema di IA è destinato a eseguire un compito preparatorio per una valutazione pertinente ai fini dei casi d'uso elencati nell'allegato III.
> Fatto salvo il primo comma, un sistema di IA di cui all'allegato III è sempre considerato ad alto rischio qualora esso effettui profilazione di persone fisiche.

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

Note: [opus] The three substantive statements reproduce Art. 6(3) (significant-risk test, conditions (a)-(d), profiling always high-risk) and cite it correctly; the closing 'considerando non vincolanti' line with padded recital citations is a framing sentence under the convention. Art. 6(4) is a documentation duty, not a criterion, so its omission does not make the answer incomplete.

---

## 41. qa-0044 (en, factual)

<!-- id: qa-0044 -->

**Question:** Can EU countries pass stricter rules to better protect employees when their bosses use AI at work?

**Answer:**

> Yes, the Union or Member States may maintain or introduce laws, regulations, or administrative provisions that are more favorable to workers regarding the protection of their rights when employers use AI systems [2]. This includes the ability to encourage or allow the application of collective agreements that provide better protection for workers [2]. Additionally, this Regulation does not affect Union law on social policy or national labour law concerning employment, working conditions, health and safety at work, or the relationship between employers and workers [1].

**Passages the answer cites**

- **[1] Recital 9**

> AI Act › Recital 9
> Harmonised rules applicable to the placing on the market, the putting into service and the use of high-risk AI systems should be laid down consistently with Regulation (EC) No 765/2008 of the European Parliament and of the Council , Decision No 768/2008/EC of the European Parliament and of the Council and Regulation (EU) 2019/1020 of the European Parliament and of the Council (New Legislative Framework).
> The harmonised rules laid down in this Regulation should apply across sectors and, in line with the New Legislative Framework, should be without prejudice to existing Union law, in particular on data protection, consumer protection, fundamental rights, employment, and protection of workers, and product safety, to which this Regulation is complementary.
> As a consequence, all rights and remedies provided for by such Union law to consumers, and other persons on whom AI systems may have a negative impact, including as regards the compensation of possible damages pursuant to Council Directive 85/374/EEC remain unaffected and fully applicable.
> Furthermore, in the context of employment and protection of workers, this Regulation should therefore not affect Union law on social policy and national labour law, in compliance with Union law, concerning employment and working conditions, including health and safety at work and the relationship between employers and workers.
> This Regulation should also not affect the exercise of fundamental rights as recognised in the Member States and at Union level, including the right or freedom to strike or to take other action covered by the specific industrial relations systems in Member States as well as the right to negotiate, to conclude and enforce collective agreements or to take collective action in accordance with national law.
> This Regulation should not affect the provisions aiming to improve working conditions in platform work laid down in a Directive of the European Parliament and of the Council on improving working conditions in platform work.
> Moreover, this Regulation aims to strengthen the effectiveness of such existing rights and remedies by establishing specific requirements and obligations, including in respect of the transparency, technical documentation and record-keeping of AI systems.
> Furthermore, the obligations placed on various operators involved in the AI value chain under this Regulation should apply without prejudice to national law, in compliance with Union law, having the effect of limiting the use of certain AI systems where such law falls outside the scope of this Regulation or pursues legitimate public interest objectives other than those pursued by this Regulation.
> For example, national labour law and law on the protection of minors, namely persons below the age of 18, taking into account the UNCRC General Comment No 25 (2021) on children’s rights in relation to the digital environment, insofar as they are not specific to AI systems and pursue other legitimate public interest objectives, should not be affected by this Regulation.

- **[2] Art. 2(11)**

> AI Act › Article 2 › Scope › paragraph 11
> This Regulation does not preclude the Union or Member States from maintaining or introducing laws, regulations or administrative provisions which are more favourable to workers in terms of protecting their rights in respect of the use of AI systems by employers, or from encouraging or allowing the application of collective agreements which are more favourable to workers.

**Provisions the golden set expects**

- **Art. 2(11)**

> AI Act › Article 2 › Scope › paragraph 11
> This Regulation does not preclude the Union or Member States from maintaining or introducing laws, regulations or administrative provisions which are more favourable to workers in terms of protecting their rights in respect of the use of AI systems by employers, or from encouraging or allowing the application of collective agreements which are more favourable to workers.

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

Note: [sonnet] Art. 2(11) says exactly this (more favourable laws and collective agreements); Recital 9 supports the labour-law point.

---

## 42. qa-0133 (it, factual)

<!-- id: qa-0133 -->

**Question:** Cosa succede se le autorità competenti non si oppongono a una misura provvisoria adottata da un altro Stato membro?

**Answer:**

> Se, entro tre mesi dal ricevimento della notifica, un'autorità di vigilanza del mercato di uno Stato membro o la Commissione non sollevano obiezioni contro una misura provvisoria adottata da un'altra autorità, tale misura è considerata giustificata [1]. Tuttavia, questo termine di tre mesi viene ridotto a soli 30 giorni nel caso in cui si verifichi una non conformità ai divieti relativi alle pratiche di IA previsti dall'articolo 5 [1].

**Passages the answer cites**

- **[1] Art. 79, par. 8**

> AI Act › Articolo 79 › Procedura a livello nazionale per i sistemi di IA che presentano un rischio › paragrafo 8
> Se, entro tre mesi dal ricevimento della notifica di cui al paragrafo 5 del presente articolo, un'autorità di vigilanza del mercato di uno Stato membro o la Commissione non sollevano obiezioni contro la misura provvisoria adottata da un'autorità di vigilanza del mercato di un altro Stato membro, tale misura è ritenuta giustificata. Ciò non pregiudica i diritti procedurali dell'operatore interessato in conformità dell'articolo 18 del regolamento (UE) 2019/1020. Il periodo di tre mesi di cui al presente paragrafo è ridotto a 30 giorni in caso di non conformità al divieto delle pratiche di IA di cui all'articolo 5 del presente regolamento.

**Provisions the golden set expects**

- **Art. 79, par. 8**

> AI Act › Articolo 79 › Procedura a livello nazionale per i sistemi di IA che presentano un rischio › paragrafo 8
> Se, entro tre mesi dal ricevimento della notifica di cui al paragrafo 5 del presente articolo, un'autorità di vigilanza del mercato di uno Stato membro o la Commissione non sollevano obiezioni contro la misura provvisoria adottata da un'autorità di vigilanza del mercato di un altro Stato membro, tale misura è ritenuta giustificata. Ciò non pregiudica i diritti procedurali dell'operatore interessato in conformità dell'articolo 18 del regolamento (UE) 2019/1020. Il periodo di tre mesi di cui al presente paragrafo è ridotto a 30 giorni in caso di non conformità al divieto delle pratiche di IA di cui all'articolo 5 del presente regolamento.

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

Note: [sonnet] Art. 79(8): three months without objection makes the provisional measure justified, reduced to 30 days for Art. 5 prohibitions; the answer reproduces it.

---

## 43. qa-0203 (it, unanswerable)

<!-- id: qa-0203 -->

**Question:** Qual è la procedura esatta da seguire per presentare un ricorso formale contro una decisione presa dalle autorità di vigilanza?

**Answer:**

> Qualsiasi persona fisica o giuridica che ritenga che vi sia stata una violazione del regolamento può presentare un reclamo alla pertinente autorità di vigilanza del mercato [1]. Tali reclami vengono presi in considerazione per le attività di vigilanza del mercato e trattati secondo le procedure specifiche stabilite dalle autorità stesse [1]. Qualora un'autorità di vigilanza del mercato adotti una decisione o sollevi un'obiezione, deve indicare i motivi e spiegare come il fornitore o potenziale fornitore possa contestare tale atto [6]. Si precisa che i considerando, come il numero 170, non sono vincolanti [3].

**Passages the answer cites**

- **[1] Art. 85**

> AI Act › Articolo 85 › Diritto di presentare un reclamo a un'autorità di vigilanza del mercato
> Fatti salvi altri ricorsi amministrativi o giurisdizionali, qualsiasi persona fisica o giuridica che abbia motivo di ritenere che vi sia stata una violazione delle disposizioni del presente regolamento può presentare un reclamo alla pertinente autorità di vigilanza del mercato.
> Conformemente al regolamento (UE) 2019/1020, tali reclami sono presi in considerazione ai fini dello svolgimento delle attività di vigilanza del mercato e sono trattati in linea con le procedure specifiche stabilite a tal fine dalle autorità di vigilanza del mercato.

- **[3] Considerando 170**

> AI Act › Considerando 170
> Il diritto dell'Unione e nazionale prevedono già mezzi di ricorso efficaci per le persone fisiche e giuridiche sui cui diritti e sulle cui libertà incide negativamente l'uso dei sistemi di IA. Fatti salvi tali mezzi di ricorso, qualsiasi persona fisica o giuridica che abbia motivo di ritenere che vi sia stata una violazione del presente regolamento dovrebbe avere il diritto di presentare un reclamo alla pertinente autorità di vigilanza del mercato.

- **[6] Art. 76, par. 4**

> AI Act › Articolo 76 › Controllo delle prove in condizioni reali da parte delle autorità di vigilanza del mercato › paragrafo 4
> Ove un'autorità di vigilanza del mercato abbia adottato una decisione di cui al paragrafo 3 o sollevato un'obiezione ai sensi dell'articolo 60, paragrafo 4, lettera b), la decisione o l'obiezione ne indica i motivi ed espone le modalità con cui il fornitore o potenziale fornitore può contestare la decisione o l'obiezione.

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

Note: [sonnet] The texts give no procedure to appeal supervisory decisions: Art. 85 covers complaints (not appeals), Art. 76(4) concerns real-world testing, Art. 99(10) only mentions effective judicial remedy; the answer blurs complaint with appeal. Unsupported: Si precisa che i considerando, come il numero 170, non sono vincolanti [3] — recital 170 does not say recitals are non-binding; Qualora un'autorità di vigilanza del mercato adotti una decisione o sollevi un'obiezione, deve indicare i motivi e spiegare come il fornitore possa contestare tale atto [6] — Art. 76(4) is limited to decisions under Art. 76(3) (testing in real world conditions) and objections under Art. 60(4)(b); the answer generalises it to any supervisory decision

---

## 44. qa-0004 (en, factual)

<!-- id: qa-0004 -->

**Question:** Can we skip some of the mandatory requirements for our high-risk AI system if we are already following other EU safety laws?

**Answer:**

> It may be possible to limit the application of certain specific requirements or obligations from the AI Act to facilitate compliance and minimize administrative burden [8]. This is possible if the existing Union harmonisation legislation provides requirements that offer an equivalent level of protection for health, safety, or fundamental rights as the AI Act requirement [8]. In such cases, the goal is to avoid duplications while still preserving the necessary level of protection [8]. Note that these points are based on recitals, which are not binding [8].

**Passages the answer cites**

- **[8] Digital Omnibus on AI, Recital 5**

> Digital Omnibus on AI › Recital 5
> Regulation (EU) 2024/1689 lays down horizontal rules for AI systems to ensure a consistent and high level of protection of public interests as regards health safety and fundamental rights.
> For high-risk AI systems referred to in Article 6(1), that Regulation applies in conjunction with the Union harmonisation legislation listed in Section A of Annex I.
> In certain cases, it is possible for such Union harmonisation legislation to lay down requirements that achieve the same or a higher level of protection of relevant public interests as achieved by the specific requirements or obligations laid down in Regulation (EU) 2024/1689.
> In that case, it should be possible to limit the application of specific requirements or obligations laid down in Regulation (EU) 2024/1689 in order to facilitate compliance, minimise administrative burden and duplications, while preserving the level of protection ensured by that Regulation.
> Such limitation should be possible where, and to the extent that, the Union harmonisation legislation listed in Section A of Annex I lays down requirements providing for an equivalent level of protection of health, safety or fundamental rights as the requirement or obligation concerned.
> The Commission should be empowered to adopt delegated acts to supplement that Regulation by identifying such cases and specifying the products concerned, the requirements or obligations that may be limited, and the conditions and scope of any limitation, ensuring that the level of protection provided by Regulation (EU) 2024/1689 is not reduced.

**Provisions the golden set expects**

- **Art. 2(13)**

> AI Act › Article 2 › Scope › paragraph 13
> For high-risk AI systems referred to in Article 6(1), the application of specific requirements or obligations laid down in Articles 9 to 15 and 17 to 25 may be limited, where and to the extent that:
> (a) Union harmonisation legislation listed in Section A of Annex I lays down requirements or obligations providing an equivalent or higher level of protection of health, safety or fundamental rights as the requirement or obligation concerned; and
> (b) such limitation does not reduce the overall level of protection provided for by this Regulation.
> By 2 August 2027, the Commission shall adopt delegated acts in accordance with Article 97 in order to supplement this Regulation by specifying the high-risk AI systems concerned, the requirements or obligations that may be limited, the conditions under which such limitation applies, and the scope of the limitation.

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

Note: [opus] The answer rests only on Omnibus Recital 5 and misses the operative Art. 2(13): the limitation covers only Arts. 9-15 and 17-25 for Art. 6(1) systems, must not reduce the overall level of protection, and works only through Commission delegated acts due by 2 August 2027, so you cannot simply skip requirements yourself. Its statements are backed by [8] and the non-binding note is framing; Art. 2(13) alone suffices as golden.

---

## 45. qa-0042 (en, factual)

<!-- id: qa-0042 -->

**Question:** What happens if a notified body's status is suspended or withdrawn?

**Answer:**

> If a notifying authority finds that a notified body no longer meets requirements or is failing its obligations, it can restrict, suspend, or withdraw that body's designation [1]. In such cases, the notified body must inform the concerned providers within 10 days [2]. The notifying authority must also assess how this affects issued certificates and may require the body to suspend or withdraw any certificates that were unduly issued [6]. Additionally, the authority must submit a report on its findings to the Commission and other Member States within three months [6]. If the Commission finds a body does not meet requirements and the Member State fails to act, the Commission may itself suspend, restrict, or withdraw the designation through an implementing act [3].

**Passages the answer cites**

- **[1] Art. 36(4)**

> AI Act › Article 36 › Changes to notifications › paragraph 4
> Where a notifying authority has sufficient reason to consider that a notified body no longer meets the requirements laid down in Article 31, or that it is failing to fulfil its obligations, the notifying authority shall without delay investigate the matter with the utmost diligence. In that context, it shall inform the notified body concerned about the objections raised and give it the possibility to make its views known. If the notifying authority comes to the conclusion that the notified body no longer meets the requirements laid down in Article 31 or that it is failing to fulfil its obligations, it shall restrict, suspend or withdraw the designation as appropriate, depending on the seriousness of the failure to meet those requirements or fulfil those obligations. It shall immediately inform the Commission and the other Member States accordingly.

- **[2] Art. 36(5)**

> AI Act › Article 36 › Changes to notifications › paragraph 5
> Where its designation has been suspended, restricted, or fully or partially withdrawn, the notified body shall inform the providers concerned within 10 days.

- **[3] Art. 37(4)**

> AI Act › Article 37 › Challenge to the competence of notified bodies › paragraph 4
> Where the Commission ascertains that a notified body does not meet or no longer meets the requirements for its notification, it shall inform the notifying Member State accordingly and request it to take the necessary corrective measures, including the suspension or withdrawal of the notification if necessary. Where the Member State fails to take the necessary corrective measures, the Commission may, by means of an implementing act, suspend, restrict or withdraw the designation. That implementing act shall be adopted in accordance with the examination procedure referred to in Article 98(2).

- **[6] Art. 36(7)**

> AI Act › Article 36 › Changes to notifications › paragraph 7
> In the event of the restriction, suspension or withdrawal of a designation, the notifying authority shall:
> (a) assess the impact on the certificates issued by the notified body;
> (b) submit a report on its findings to the Commission and the other Member States within three months of having notified the changes to the designation;
> (c) require the notified body to suspend or withdraw, within a reasonable period of time determined by the authority, any certificates which were unduly issued, in order to ensure the continuing conformity of high-risk AI systems on the market;
> (d) inform the Commission and the Member States about certificates the suspension or withdrawal of which it has required;
> (e) provide the national competent authorities of the Member State in which the provider has its registered place of business with all relevant information about the certificates of which it has required the suspension or withdrawal; that authority shall take the appropriate measures, where necessary, to avoid a potential risk to health, safety or fundamental rights.

**Provisions the golden set expects**

- **Art. 36(5)**

> AI Act › Article 36 › Changes to notifications › paragraph 5
> Where its designation has been suspended, restricted, or fully or partially withdrawn, the notified body shall inform the providers concerned within 10 days.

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

Note: [opus] Statements match Art. 36(4), 36(5), 36(7) and 37(4) (with 'may' softening 36(7)(c)'s 'shall'), but the answer omits what happens to the body's certificates: Art. 36(8) keeps them valid during a suspension or restriction under conditions and Art. 36(9) for nine months after a withdrawal. Art. 36(8), which governs exactly the suspension case, is missing from the golden set (36(9) is already acceptable); Art. 37(4) is about who suspends, not what follows.

---

## 46. qa-0161 (it, factual)

<!-- id: qa-0161 -->

**Question:** Quali sono le diverse situazioni possibili riguardo alla presenza di un sistema di intelligenza artificiale sul mercato?

**Answer:**

> In base ai considerando, che non sono vincolanti, un sistema di IA può essere immesso sul mercato, messo in servizio o utilizzato [2][5][6][7][8]. In situazioni eccezionali di pubblica sicurezza o tutela della vita, della salute e dell'ambiente, le autorità di vigilanza possono autorizzare l'immissione sul mercato di sistemi che non hanno ancora superato la valutazione della conformità [1]. Inoltre, le autorità di contrasto o di protezione civile possono mettere in servizio sistemi ad alto rischio senza previa autorizzazione, purché la richiesta venga presentata durante o dopo l'uso senza indebito ritardo [1]. Infine, il regolamento si applica anche a sistemi che non sono immessi sul mercato o messi in servizio nell'Unione, qualora l'output prodotto sia destinato all'uso nell'Unione [7].

**Passages the answer cites**

- **[1] Considerando 130**

> AI Act › Considerando 130
> La disponibilità in tempi rapidi di tecnologie innovative può, a determinate condizioni, essere fondamentale per la salute e la sicurezza delle persone, per la tutela dell'ambiente e la protezione dai cambiamenti climatici e per la società nel suo insieme. È pertanto opportuno che, per motivi eccezionali di pubblica sicurezza o di tutela della vita e della salute delle persone fisiche, di tutela dell'ambiente nonché di protezione dei principali beni industriali e infrastrutturali, le autorità di vigilanza del mercato possano autorizzare l'immissione sul mercato o la messa in servizio di sistemi di IA che non sono stati sottoposti a una valutazione della conformità. In situazioni debitamente giustificate come previsto dal presente regolamento, le autorità di contrasto o le autorità di protezione civile possono mettere in servizio uno specifico sistema di IA ad alto rischio senza l'autorizzazione dell'autorità di vigilanza del mercato, a condizione che tale autorizzazione sia richiesta durante o dopo l'uso senza indebito ritardo.

- **[2] Considerando 44**

> AI Act › Considerando 44
> Sussistono serie preoccupazioni in merito alla base scientifica dei sistemi di IA volti a identificare o inferire emozioni, in particolare perché l'espressione delle emozioni varia notevolmente in base alle culture e alle situazioni e persino in relazione a una stessa persona. Tra le principali carenze di tali sistemi figurano la limitata affidabilità, la mancanza di specificità e la limitata generalizzabilità. Pertanto, i sistemi di IA che identificano o inferiscono emozioni o intenzioni di persone fisiche sulla base dei loro dati biometrici possono portare a risultati discriminatori e possono essere invasivi dei diritti e delle libertà delle persone interessate. Considerando lo squilibrio di potere nel contesto del lavoro o dell'istruzione, combinato con la natura invasiva di tali sistemi, questi ultimi potrebbero determinare un trattamento pregiudizievole o sfavorevole di talune persone fisiche o di interi gruppi di persone fisiche. È pertanto opportuno vietare l'immissione sul mercato, la messa in servizio o l'uso di sistemi di IA destinati a essere utilizzati per rilevare lo stato emotivo delle persone in situazioni relative al luogo di lavoro e all'istruzione. Tale divieto non dovrebbe riguardare i sistemi di IA immessi sul mercato esclusivamente per motivi medici o di sicurezza, come i sistemi destinati all'uso terapeutico.

- **[5] Considerando 1**

> AI Act › Considerando 1
> Lo scopo del presente regolamento è migliorare il funzionamento del mercato interno istituendo un quadro giuridico uniforme in particolare per quanto riguarda lo sviluppo, l'immissione sul mercato, la messa in servizio e l'uso di sistemi di intelligenza artificiale (sistemi di IA) nell'Unione, in conformità dei valori dell'Unione, promuovere la diffusione di un'intelligenza artificiale (IA) antropocentrica e affidabile, garantendo nel contempo un livello elevato di protezione della salute, della sicurezza e dei diritti fondamentali sanciti dalla Carta dei diritti fondamentali dell'Unione europea («Carta»), compresi la democrazia, lo Stato di diritto e la protezione dell'ambiente, proteggere contro gli effetti nocivi dei sistemi di IA nell'Unione, nonché promuovere l'innovazione. Il presente regolamento garantisce la libera circolazione transfrontaliera di beni e servizi basati sull'IA, impedendo così agli Stati membri di imporre restrizioni allo sviluppo, alla commercializzazione e all'uso di sistemi di IA, salvo espressa autorizzazione del presente regolamento.

- **[6] Considerando 24**

> AI Act › Considerando 24
> Se, e nella misura in cui, i sistemi di IA sono immessi sul mercato, messi in servizio o utilizzati con o senza modifica di tali sistemi per scopi militari, di difesa o di sicurezza nazionale, essi dovrebbero essere esclusi dall'ambito di applicazione del presente regolamento indipendentemente dal tipo di entità che svolge tali attività, ad esempio se si tratta di un'entità pubblica o privata.
> Per quanto riguarda gli scopi militari e di difesa, tale esclusione è giustificata sia dall'articolo 4, paragrafo 2, TUE sia dalle specificità della politica di difesa comune degli Stati membri e dell'Unione di cui al titolo V, capo 2, TUE che sono soggette al diritto internazionale pubblico, che costituisce pertanto il quadro giuridico più appropriato per la regolamentazione dei sistemi di IA nel contesto dell'uso letale della forza e di altri sistemi di IA nel contesto delle attività militari e di difesa.
> Per quanto riguarda le finalità di sicurezza nazionale, l'esclusione è giustificata sia dal fatto che la sicurezza nazionale resta di esclusiva competenza degli Stati membri ai sensi dell'articolo 4, paragrafo 2, TUE, sia dalla natura specifica e dalle esigenze operative delle attività di sicurezza nazionale, nonché dalle specifiche norme nazionali applicabili a tali attività.
> Tuttavia, se un sistema di IA sviluppato, immesso sul mercato, messo in servizio o utilizzato per scopi militari, di difesa o di sicurezza nazionale è usato al di fuori di tali finalità, in via temporanea o permanente, per altri scopi, ad esempio a fini civili o umanitari, per scopi di attività di contrasto o di sicurezza pubblica, tale sistema rientrerebbe nell'ambito di applicazione del presente regolamento.
> In tal caso, l'entità che utilizza il sistema di IA per finalità diverse da quelle militari, di difesa o di sicurezza nazionale dovrebbe garantire la conformità del sistema di IA al presente regolamento, a meno che il sistema non sia già conforme al presente regolamento.
> Rientrano nell'ambito di applicazione del presente regolamento i sistemi di IA immessi sul mercato o messi in servizio per una finalità esclusa, ossia militare, di difesa o di sicurezza nazionale, e per una o più finalità non escluse, ad esempio scopi civili o attività di contrasto, e i fornitori di tali sistemi dovrebbero garantire la conformità al presente regolamento.
> In tali casi, il fatto che un sistema di IA possa rientrare nell'ambito di applicazione del presente regolamento non dovrebbe incidere sulla possibilità per le entità che svolgono attività militari, di sicurezza nazionale e di difesa, indipendentemente dal tipo di entità che svolge tali attività, di utilizzare sistemi di IA per scopi di sicurezza nazionale, militari e di difesa, l'uso dei quali è escluso dall'ambito di applicazione del presente regolamento.
> Un sistema di IA immesso sul mercato per scopi civili o di attività di contrasto che è utilizzato con o senza modifiche a fini militari, di difesa o di sicurezza nazionale non dovrebbe rientrare nell'ambito di applicazione del presente regolamento, indipendentemente dal tipo di entità che svolge tali attività.

- **[7] Considerando 22**

> AI Act › Considerando 22
> Alla luce della loro natura di sistemi digitali, è opportuno che determinati sistemi di IA rientrino nell'ambito di applicazione del presente regolamento anche quando non sono immessi sul mercato, né messi in servizio, né utilizzati nell'Unione.
> È il caso, ad esempio, di un operatore stabilito nell'Unione che appalta alcuni servizi a un operatore stabilito in un paese terzo in relazione a un'attività che deve essere svolta da un sistema di IA che sarebbe classificato ad alto rischio.
> In tali circostanze il sistema di IA utilizzato dall'operatore in un paese terzo potrebbe trattare dati raccolti nell'Unione e da lì trasferiti nel rispetto della legge, e fornire all'operatore appaltante nell'Unione l'output di tale sistema di IA risultante da tale trattamento, senza che tale sistema di IA sia immesso sul mercato, messo in servizio o utilizzato nell'Unione.
> Al fine di impedire l'elusione del presente regolamento e di garantire una protezione efficace delle persone fisiche che si trovano nell'Unione, è opportuno che il presente regolamento si applichi anche ai fornitori e ai deployer di sistemi di IA stabiliti in un paese terzo, nella misura in cui l'output prodotto da tali sistemi è destinato a essere utilizzato nell'Unione.
> Cionondimeno, per tener conto degli accordi vigenti e delle esigenze particolari per la cooperazione futura con partner stranieri con cui sono scambiate informazioni e elementi probatori, il presente regolamento non dovrebbe applicarsi alle autorità pubbliche di un paese terzo e alle organizzazioni internazionali che agiscono nel quadro della cooperazione o di accordi internazionali conclusi a livello dell'Unione o nazionale per la cooperazione delle autorità giudiziarie e di contrasto con l'Unione o con gli Stati membri, a condizione che il paese terzo o le organizzazioni internazionali pertinenti forniscano garanzie adeguate per quanto riguarda la protezione dei diritti e delle libertà fondamentali delle persone.
> Se del caso, ciò può riguardare le attività di entità incaricate dai paesi terzi di svolgere compiti specifici a sostegno di tale cooperazione delle autorità giudiziarie e di contrasto.
> Tali quadri per la cooperazione o accordi sono stati istituiti bilateralmente tra Stati membri e paesi terzi o tra l'Unione europea, Europol e altre agenzie dell'Unione e paesi terzi e organizzazioni internazionali.
> Le autorità competenti per il controllo delle autorità giudiziarie e di contrasto ai sensi del presente regolamento dovrebbero valutare se tali quadri per la cooperazione o accordi internazionali includano garanzie adeguate per quanto riguarda la protezione dei diritti e delle libertà fondamentali delle persone.
> Le autorità nazionali destinatarie e le istituzioni, gli organi e gli organismi dell'Unione che si avvalgono di tali output nell'Unione, restano responsabili di garantire che il loro utilizzo sia conforme al diritto dell'Unione.
> In caso di revisione di tali accordi internazionali o di conclusione di nuovi accordi internazionali in futuro, le parti contraenti dovrebbero adoperarsi quanto più possibile per allineare tali accordi ai requisiti del presente regolamento.

- **[8] Considerando 29**

> AI Act › Considerando 29
> Le tecniche di manipolazione basate sull'IA possono essere utilizzate per persuadere le persone ad adottare comportamenti indesiderati o per indurle con l'inganno a prendere decisioni in modo da sovvertirne e pregiudicarne l'autonomia, il processo decisionale e la libera scelta.
> L'immissione sul mercato, la messa in servizio o l'uso di determinati sistemi di IA con l'obiettivo o l'effetto di distorcere materialmente il comportamento umano, con il rischio di causare danni significativi, in particolare aventi effetti negativi sufficientemente importanti sulla salute fisica, psicologica o sugli interessi finanziari, sono particolarmente pericolosi e dovrebbero pertanto essere vietati.
> Tali sistemi di IA impiegano componenti subliminali quali stimoli audio, grafici e video che le persone non sono in grado di percepire poiché tali stimoli vanno al di là della percezione umana o altre tecniche manipolative o ingannevoli che sovvertono o pregiudicano l'autonomia, il processo decisionale o la libera scelta di una persona senza che sia consapevole di tali tecniche o, se ne è consapevole, senza che sia in grado di controllarle o resistervi o possa evitare l'inganno.
> Ciò potrebbe essere facilitato, ad esempio, da interfacce cervello-computer o dalla realtà virtuale, in quanto queste consentono un livello più elevato di controllo degli stimoli presentati alle persone, nella misura in cui possono distorcerne materialmente il comportamento in modo significativamente nocivo.
> In aggiunta, i sistemi di IA possono inoltre sfruttare in altro modo le vulnerabilità di una persona o di uno specifico gruppo di persone dovute all'età, a disabilità ai sensi della direttiva (UE) 2019/882 del Parlamento europeo e del Consiglio o a una specifica situazione sociale o economica che potrebbe rendere tali persone più vulnerabili allo sfruttamento, come le persone che vivono in condizioni di povertà estrema e le minoranze etniche o religiose.
> Tali sistemi di IA possono essere immessi sul mercato, messi in servizio o utilizzati con l'obiettivo o l'effetto di distorcere materialmente il comportamento di una persona e in un modo che provochi o possa verosimilmente provocare a tale persona o a un'altra persona o gruppo di persone un danno significativo, compresi danni che possono essere accumulati nel tempo, e dovrebbero pertanto essere vietati.
> Potrebbe non essere possibile presumere che vi sia l'intenzione di distorcere il comportamento qualora la distorsione sia determinata da fattori esterni al sistema di IA, che sfuggono al controllo del fornitore o del deployer, ossia fattori che non possono essere ragionevolmente prevedibili e non possono quindi essere attenuati dal fornitore o dal deployer del sistema di IA.
> In ogni caso, non è necessario che il fornitore o il deployer abbiano l'intento di provocare un danno significativo, purché tale danno derivi da pratiche manipolative o di sfruttamento consentite dall'IA.
> Il divieto di tali pratiche di IA è complementare alle disposizioni contenute nella direttiva 2005/29/CE del Parlamento europeo e del Consiglio , in particolare le pratiche commerciali sleali che comportano danni economici o finanziari per i consumatori sono vietate in ogni circostanza, indipendentemente dal fatto che siano attuate attraverso sistemi di IA o in altro modo.
> I divieti di pratiche manipolative e di sfruttamento di cui al presente regolamento non dovrebbero pregiudicare le pratiche lecite nel contesto di trattamenti medici, quali il trattamento psicologico di una malattia mentale o la riabilitazione fisica, quando tali pratiche sono svolte conformemente al diritto applicabile e alle norme in ambito medico, ad esempio il consenso esplicito delle persone fisiche o dei loro rappresentanti legali.
> Inoltre, le pratiche commerciali comuni e legittime, ad esempio nel settore della pubblicità, che sono conformi alla normativa applicabile non dovrebbero essere considerate di per sé come pratiche consentite dall’IA manipol [...]

**Provisions the golden set expects**

- **Allegato VIII, Sezione A, punto 7**

> AI Act › Allegato VIII › Informazioni da presentare all'atto della registrazione di sistemi di IA ad alto rischio in conformità dell'articolo 49 › Sezione A - Informazioni che i fornitori di sistemi di IA ad alto rischio devono › punto 7
> Le seguenti informazioni devono essere fornite e successivamente aggiornate in relazione ai sistemi di IA ad alto rischio che devono essere registrati a norma dell'articolo 49, paragrafo 1:
> lo status del sistema di IA (sul mercato, o in servizio; non più immesso sul mercato/in servizio, richiamato);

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
- [ ] incomplete: other provisions answer it too
- [ ] wrong: the expected provisions do not answer it, or the texts do answer a question marked as not answered
- [x] the question itself is unclear or flawed

Note: [opus] The answer assembles unrelated recitals (130, 22, 44) instead of the status values in Annex VIII Section A point 7 / Section B point 8 (on the market or in service, no longer placed, recalled), so it misses the point; its statements are nonetheless backed by the recitals cited (e.g. Recital 1 and 44 literally name placing on the market, putting into service and use). The question is too vague to tie to registration status, since Art. 3 definitions of placing on the market, putting into service, recall and withdrawal fit it equally.

---

## 47. qa-0102 (it, factual)

<!-- id: qa-0102 -->

**Question:** Come vengono gestite le informazioni e i documenti che le autorità pubbliche ricevono secondo queste regole?

**Answer:**

> Le informazioni e i documenti ottenuti dalle autorità pubbliche devono essere trattati nel rispetto degli obblighi di riservatezza stabiliti dall'articolo 78 [3]. Le autorità devono richiedere solo i dati strettamente necessari per valutare il rischio dei sistemi di IA e per esercitare i propri poteri [7]. È inoltre richiesto di adottare misure di cibersicurezza adeguate per proteggere la sicurezza e la riservatezza dei dati, cancellandoli non appena non sono più necessari [7]. La riservatezza deve essere garantita per tutelare, tra gli altri, i segreti commerciali, gli interessi di sicurezza nazionale e l'integrità dei procedimenti penali o amministrativi [8].

**Passages the answer cites**

- **[3] Art. 77, par. 4**

> AI Act › Articolo 77 › Poteri delle autorità che tutelano i diritti fondamentali e cooperazione con le autorità di vigilanza del mercato › paragrafo 4
> Qualsiasi informazione o documentazione ottenuta a norma del presente articolo dalle autorità o dagli organismi pubblici nazionali di cui al paragrafo 1 del presente articolo è trattata in conformità degli obblighi di riservatezza stabiliti all'articolo 78.

- **[7] Art. 78, par. 2**

> AI Act › Articolo 78 › Riservatezza › paragrafo 2
> Le autorità che partecipano all'applicazione del presente regolamento a norma del paragrafo 1 richiedono solo i dati strettamente necessari per la valutazione del rischio posto dai sistemi di IA e per l'esercizio dei loro poteri conformemente al presente regolamento e al regolamento (UE) 2019/1020. Esse pongono in essere misure di cibersicurezza adeguate ed efficaci per proteggere la sicurezza e la riservatezza delle informazioni e dei dati ottenuti e cancellano i dati raccolti non appena non sono più necessari per lo scopo per il quale sono stati ottenuti, conformemente al diritto dell'Unione o nazionale applicabile.

- **[8] Art. 78, par. 1**

> AI Act › Articolo 78 › Riservatezza › paragrafo 1
> In conformità del diritto dell'Unione o nazionale, la Commissione, le autorità di vigilanza del mercato e gli organismi notificati, nonché le altre persone fisiche o giuridiche che partecipano all'applicazione del presente regolamento, garantiscono la riservatezza delle informazioni e dei dati ottenuti nello svolgimento dei loro compiti e delle loro attività in modo da tutelare, in particolare:
> a) i diritti di proprietà intellettuale e le informazioni commerciali riservate o i segreti commerciali di una persona fisica o giuridica, compreso il codice sorgente, tranne nei casi di cui all'articolo 5 della direttiva (UE) 2016/943 del Parlamento europeo e del Consiglio;
> b) l'efficace attuazione del presente regolamento, in particolare ai fini delle ispezioni, delle indagini e degli audit;
> c) gli interessi pubblici e di sicurezza nazionale;
> d) lo svolgimento del procedimento penale o amministrativo;
> e) le informazioni classificate a norma del diritto dell'Unione o nazionale.

**Provisions the golden set expects**

- **Art. 78, par. 1**

> AI Act › Articolo 78 › Riservatezza › paragrafo 1
> In conformità del diritto dell'Unione o nazionale, la Commissione, le autorità di vigilanza del mercato e gli organismi notificati, nonché le altre persone fisiche o giuridiche che partecipano all'applicazione del presente regolamento, garantiscono la riservatezza delle informazioni e dei dati ottenuti nello svolgimento dei loro compiti e delle loro attività in modo da tutelare, in particolare:
> a) i diritti di proprietà intellettuale e le informazioni commerciali riservate o i segreti commerciali di una persona fisica o giuridica, compreso il codice sorgente, tranne nei casi di cui all'articolo 5 della direttiva (UE) 2016/943 del Parlamento europeo e del Consiglio;
> b) l'efficace attuazione del presente regolamento, in particolare ai fini delle ispezioni, delle indagini e degli audit;
> c) gli interessi pubblici e di sicurezza nazionale;
> d) lo svolgimento del procedimento penale o amministrativo;
> e) le informazioni classificate a norma del diritto dell'Unione o nazionale.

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

Note: [opus] The answer accurately summarises Art. 77(4), Art. 78(2) and Art. 78(1), which together answer how information obtained by authorities is handled. Art. 78(3) covers only a niche case (high-risk systems under Annex III points 1, 6, 7 used by law-enforcement, border, migration or asylum authorities), so a careful reader does not need it.

---

## 48. qa-0060 (en, factual)

<!-- id: qa-0060 -->

**Question:** How should organizations applying to become conformity assessment bodies identify the specific kinds of AI systems they will cover?

**Answer:**

> When applying for designation, conformity assessment bodies must use the lists of codes, categories, and corresponding types of AI systems provided in Annex XIV to specify the types of AI systems they cover [5]. The application must also include a description of the types of AI systems for which the body claims to be competent [3]. According to non-binding recitals, this list of codes includes AIP codes for AI systems covered by product legislation, AIB codes for biometric AI systems, and AIH codes for specific underlying technologies [1][2]. These codes help create a multi-dimensional typology to ensure that notified bodies are fully competent in the systems they assess [2].

**Passages the answer cites**

- **[1] Digital Omnibus on AI, Recital 43**

> Digital Omnibus on AI › Recital 43
> Conformity assessments of high-risk AI systems pursuant to Regulation (EU) 2024/1689 can require the involvement of conformity assessment bodies.
> Only conformity assessment bodies that have been designated pursuant to that Regulation are able to carry out conformity assessments, and only for the activities related to the categories and types of AI systems concerned.
> To enable the specification of the scope of the designation of conformity assessment bodies notified pursuant to Article 30 of Regulation (EU) 2024/1689, it is necessary to draw up a list of codes, categories, and corresponding types of AI systems.
> The list of codes should take into account whether the AI system is a component of a product or itself a product covered by the Union harmonisation legislation listed in Annex I to Regulation (EU) 2024/1689 (referred to as ‘AIP codes’, for AI systems covered by product legislation), or a system listed in Annex III to that Regulation, which currently concerns only biometric AI systems referred to in point (1) of Annex III (referred to as ‘AIB codes’, for biometric AI systems).
> Both AIP codes and AIB codes are vertical codes.
> The AIP codes are reference codes that provide a link to the Union harmonisation legislation listed in Section A of Annex I to Regulation (EU) 2024/1689.
> The AIB codes are new codes specific to Regulation (EU) 2024/1689 that identify biometric AI systems referred to in point (1) of Annex III to that Regulation.
> The list of codes should also take into account specific types and underlying technologies of AI systems (referred to as ‘AIH codes’, for horizontal AI system codes).
> The AIH codes are new AI technology-specific codes and can be applied in conjunction with AIP or AIB vertical codes.
> The AIH codes cover the underlying types and technologies of AI systems.
> The list of codes, comprising three categories, should provide for a multi-dimensional typology of AI systems which ensures that conformity assessment bodies designated as notified bodies are fully competent in regard to the AI systems they are required to assess.

- **[2] Digital Omnibus on AI, Recital 43**

> Digital Omnibus on AI › Recital 43
> Conformity assessments of high-risk AI systems pursuant to Regulation (EU) 2024/1689 can require the involvement of conformity assessment bodies.
> Only conformity assessment bodies that have been designated pursuant to that Regulation are able to carry out conformity assessments, and only for the activities related to the categories and types of AI systems concerned.
> To enable the specification of the scope of the designation of conformity assessment bodies notified pursuant to Article 30 of Regulation (EU) 2024/1689, it is necessary to draw up a list of codes, categories, and corresponding types of AI systems.
> The list of codes should take into account whether the AI system is a component of a product or itself a product covered by the Union harmonisation legislation listed in Annex I to Regulation (EU) 2024/1689 (referred to as ‘AIP codes’, for AI systems covered by product legislation), or a system listed in Annex III to that Regulation, which currently concerns only biometric AI systems referred to in point (1) of Annex III (referred to as ‘AIB codes’, for biometric AI systems).
> Both AIP codes and AIB codes are vertical codes.
> The AIP codes are reference codes that provide a link to the Union harmonisation legislation listed in Section A of Annex I to Regulation (EU) 2024/1689.
> The AIB codes are new codes specific to Regulation (EU) 2024/1689 that identify biometric AI systems referred to in point (1) of Annex III to that Regulation.
> The list of codes should also take into account specific types and underlying technologies of AI systems (referred to as ‘AIH codes’, for horizontal AI system codes).
> The AIH codes are new AI technology-specific codes and can be applied in conjunction with AIP or AIB vertical codes.
> The AIH codes cover the underlying types and technologies of AI systems.
> The list of codes, comprising three categories, should provide for a multi-dimensional typology of AI systems which ensures that conformity assessment bodies designated as notified bodies are fully competent in regard to the AI systems they are required to assess.

- **[3] Art. 29(2)**

> AI Act › Article 29 › Application of a conformity assessment body for notification › paragraph 2
> The application for notification shall be accompanied by a description of the conformity assessment activities, the conformity assessment module or modules and the types of AI systems for which the conformity assessment body claims to be competent, as well as by an accreditation certificate, where one exists, issued by a national accreditation body attesting that the conformity assessment body fulfils the requirements laid down in Article 31.
> Any valid document related to existing designations of the applicant notified body under any other Union harmonisation legislation shall be added.

- **[5] Annex XIV, point 4**

> AI Act › Annex XIV › 4. Application for designation
> The list of codes, categories and corresponding types of AI systems for the purpose of the notification procedure referred to in Article 30 specifying the scope of the designation as notified bodies
> Conformity assessment bodies shall use the lists of codes, categories and corresponding types of AI systems set out in this Annex when specifying the types of AI systems in the application for designation referred to in Article 29.

**Provisions the golden set expects**

- **Annex XIV, point 4**

> AI Act › Annex XIV › 4. Application for designation
> The list of codes, categories and corresponding types of AI systems for the purpose of the notification procedure referred to in Article 30 specifying the scope of the designation as notified bodies
> Conformity assessment bodies shall use the lists of codes, categories and corresponding types of AI systems set out in this Annex when specifying the types of AI systems in the application for designation referred to in Article 29.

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

Note: [opus] Annex XIV point 4 [5] and Art. 29(2) [3] back the core statements and the AIP/AIB/AIH description and the multi-dimensional typology match Omnibus Recital 43 [1][2]; 'according to non-binding recitals' is a framing phrase under the convention, not an unsupported claim.

