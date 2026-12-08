# Error review

Misses (labeled cases with no matching shown quote): 23 in total, 20 sampled.
Shown quotes that match no label: 457 in total, 20 sampled.

## Patterns in the sample

| Pattern | Misses | Unmatched quotes |
| --- | --- | --- |
| Quote over 150 words that holds the labeled clause (a quote over 150 words never matches) | 5 | 1 |
| Labeled clause quoted, dropped by the word for word check: a page number or footer sits inside the clause | 7 | 0 |
| Labeled clause quoted, dropped by the word for word check: a changed word or word order | 2 | 0 |
| No quote of this type | 3 | 0 |
| The model quoted the sentence next to the label | 2 | 0 |
| The model quoted other sentences of the contract | 1 | 0 |
| Another kind of clause that shares a word or topic with the type | 0 | 10 |
| A clause of another of the four types, labeled as that type | 0 | 2 |
| A kind the prompt lists under "Not this type" | 0 | 1 |
| A heading from the table of contents | 0 | 1 |
| For a lawyer: reads like a clause of this type and has no label of this type | 0 | 5 |
| Total | 20 | 20 |

- Two shown quotes in the misses (IMPCOTECHNOLOGIES and VALENCETECHNOLOGY, Non-Compete) are also marked for a lawyer; they are not in the counts above.
- "For a lawyer" marks a quote that may be a real clause without a label. It does not say the label is wrong.

## Checked on the full lists

- All 23 misses, sorted with the same patterns: quote over 150 words that holds the labeled clause 7; labeled clause quoted but dropped by the word for word check 10 (page number, footer or other page layout text inside the clause 8, a changed word or word order 2); no quote 3; the sentence next to the label 2; other sentences 1. A dropped quote counts when its longest word for word start lands on the labeled span.
- All 44 quotes the word for word check dropped: 26 break where the contract has a page number, a "Page N of M" line, a "Source:" footer or a document code between the part the quote matches and the rest of the quote.
- All 19 shown quotes over 150 words: 12 hold a labeled span of their type; in 7 of those labeled cases no other shown quote matches, so the case counts as missed. In 3 of those 7 the labeled span is itself over 150 words.
- All 457 unmatched quotes, sorted by rule: over 150 words 19; matches a label of another of the four types 65; under 6 words 11; the rest 362. In the sample the same rules give 1, 3, 1 and 15.
- A second read of 30 quotes from those 362 (random, seed 7, none from the sample above): 23 another kind of clause (4 of them a kind the prompt lists under "Not this type"), 7 for a lawyer.

## Misses

### AgapeAtpCorp_20191202_10-KA_EX-10.1_11911128_EX-10.1_Supply Agreement | Non-Compete

Contract: AgapeAtpCorp_20191202_10-KA_EX-10.1_11911128_EX-10.1_Supply Agreement
Clause type: Non-Compete
Labeled span: "The Manufacturer agrees that the Customer has the right under this agreement to consider, source, promote, market and sell other product outside of the products listed in Schedule A of this agreement in line with the following assumptions: That they are non-competing products to the range of products or those products listed in schedule A of this agreement."
Shown quotes of this type:
- "The Manufacturer covenants not to sell any product listed in this agreement, or product name (as listed in schedule A of this agreement) to any other party without prior written consent of the Customer."

Pattern: labeled clause quoted, dropped by the word for word check: the model put the two halves of the labeled sentence in reverse order. The shown quote is a different clause (a ban on selling the listed products to others).

### BABCOCK_WILCOXENTERPRISES,INC_08_04_2015-EX-10.17-INTELLECTUAL PROPERTY AGREEMENT between THE BABCOCK _ WILCOX COMPANY and BABCOCK _ WILCOX ENTERPRISES, INC. | Exclusivity

Contract: BABCOCK_WILCOXENTERPRISES,INC_08_04_2015-EX-10.17-INTELLECTUAL PROPERTY AGREEMENT between THE BABCOCK _ WILCOX COMPANY and BABCOCK _ WILCOX ENTERPRISES, INC.
Clause type: Exclusivity
Labeled span: "SpinCo shall have the sole right to use the title Steam/its generation and use to publish future editions of the Steam Book."
Shown quotes of this type:
- "As between RemainCo and SpinCo, unless otherwise agreed in writing by RemainCo or any member of the RemainCo Group and SpinCo or any member of the SpinCo Group, any and all Intellectual Property created, conceived, or actually reduced to practice by or on behalf of RemainCo or any member of the RemainCo Group after the Distribution Date, including, without limitation, ..."
- "SpinCo shall have no obligation to notify RemainCo or any member of the RemainCo Group of any such improvements or modifications or to disclose or license any such improvements or modifications to RemainCo or any member of the RemainCo Group."
- "(b) RemainCo, for itself and as representative of all other members of the RemainCo Group, hereby grants to SpinCo (x) a perpetual, irrevocable, exclusive, royalty-free, worldwide right and license with the right to grant sublicenses (solely as set forth in Section 5.6) to use the RemainCo Know-How currently or previously used in connection with the SpinCo Business or otherwise in ..."
- "(a) RemainCo (i) shall not use or exploit the Licensed RemainCo Intellectual Property in the SpinCo Core Field and (ii) shall not, and shall not permit any member of the RemainCo Group to, license, provide or otherwise grant to any Third Party the right to use, exploit or access any Licensed RemainCo Intellectual Property in the SpinCo Core Field."
- "(b) SpinCo (i) shall not use or exploit the Licensed SpinCo Intellectual Property in the RemainCo Core Field and (ii) shall not, and shall not permit any member of the SpinCo Group to, license, provide or otherwise grant to any Third Party the right to use, exploit or access any Licensed SpinCo Intellectual Property in the RemainCo Core Field."
- "With respect to any Licensed RemainCo Intellectual Property to which RemainCo has granted SpinCo an exclusive license hereunder, as between RemainCo and SpinCo, RemainCo shall have the first right to initiate, prosecute and control any action or proceeding to restrain infringement or misappropriation of such Licensed RemainCo Intellectual Property in the SpinCo Core Field, and, for purposes of clarity, the ..."

Pattern: quote over 150 words: the model quoted another labeled license grant of this type in full (269 words; that label is 268 words). The sole-right sentence shown here got no quote. Two more quotes on labeled grants were dropped at page numbers.

### CYBERIANOUTPOSTINC_07_09_1998-EX-10.13-PROMOTION AGREEMENT | Non-Compete

Contract: CYBERIANOUTPOSTINC_07_09_1998-EX-10.13-PROMOTION AGREEMENT
Clause type: Non-Compete
Labeled span: "During the Term, CNET will not enter into more than two other agreements under which CNET receives consideration from a Competing Computer Products Retailer for displaying permanent links to or other fixed promotions for such Competing Computer Products Retailer on any CNET Site; provided that the foregoing will not restrict the display of(a) standard advertisements for any Competing Computer Products Retailer or its products or (b) any promotions within COMPUTERS.COM or within CNET's Snap! Online service (which are expressly excluded from this provision)."
Shown quotes of this type: no quote of this type

Pattern: no quote of this type. The label caps the promotion deals CNET may make with competing retailers.

### Columbia Laboratories, (Bermuda) Ltd. - AMEND NO. 2 TO MANUFACTURING AND SUPPLY AGREEMENT | Anti-Assignment

Contract: Columbia Laboratories, (Bermuda) Ltd. - AMEND NO. 2 TO MANUFACTURING AND SUPPLY AGREEMENT
Clause type: Anti-Assignment
Labeled span: "Neither party shall, without the prior written consent (not to be unreasonably withheld or delayed) of the other party having been obtained, assign or transfer this Agreement to any person or entity, in whole or in part (and any attempt to do so shall be void), provided that, each party may assign or transfer this Agreement without such consent to any Affiliate or to any successor by merger of such party, or upon a sale or other transfer of all or substantially all of such party's assets or business to which the subject matter of this Agreement pertains, provided that the acquirer of the business confirms to the Supplier in writing its agreement to be bound by all of the ..."
Shown quotes of this type:
- "Neither party shall, without the prior written consent (not to be unreasonably withheld or delayed) of the other party having been obtained, assign or transfer this Agreement to any person or entity, in whole or in part (and any attempt to do so shall be void), provided that, each party may assign or transfer this Agreement without such consent to ..."

Pattern: quote over 150 words (176): it holds the whole labeled clause and part of the next labeled sentence.

### DovaPharmaceuticalsInc_20181108_10-Q_EX-10.2_11414857_EX-10.2_Promotion Agreement | Change of Control

Contract: DovaPharmaceuticalsInc_20181108_10-Q_EX-10.2_11414857_EX-10.2_Promotion Agreement
Clause type: Change of Control
Labeled span: "Notwithstanding the foregoing, (a) either Party may, without the other Party's consent, assign this Agreement and its rights and obligations hereunder in whole or in part to an Affiliate; and (b) Dova may assign this Agreement to a successor in interest in connection with the sale or other transfer of all or substantially all of Dova's assets or rights relating to the Product; provided that such assignee shall remain subject to all of the terms and conditions hereof in all respects and shall assume all obligations of Dova hereunder whether accruing before or after such assignment."
Shown quotes of this type:
- "Notwithstanding the above, the sole remedy of Dova for breach of this Section 4.1.2 shall be (i) the adjustment to the promotion fee as set forth in Section 6.1.2 and (ii) the termination right set out in Section 12.2.2."
- "12.2.7 by a Party immediately upon written notice to the other Party upon the filing or institution of bankruptcy, reorganization, liquidation or receivership proceedings with respect to such other Party, or upon an assignment of a substantial portion of the assets for the benefit of creditors by such other Party, or in the event a receiver or custodian is appointed ..."

Pattern: labeled clause quoted, dropped by the word for word check: the model began part (b) with "but" where the text has "and". The shown quotes are a remedy sentence and an insolvency termination.

### EbixInc_20010515_10-Q_EX-10.3_4049767_EX-10.3_Co-Branding Agreement | Change of Control

Contract: EbixInc_20010515_10-Q_EX-10.3_4049767_EX-10.3_Co-Branding Agreement
Clause type: Change of Control
Labeled span: "Either party may terminate immediately upon written notice if the other party (i) ceases to function as a going concern or to conduct operations in the normal course of business; (ii) has a petition filed against it under any state or federal bankruptcy law which petition has not been dismissed or set aside within ninety (90) days of its filing, or if (a) About sells all or substantially all of the assets of such party or any event or series of event whereby any entity acquires beneficial ownership of the capital stock of such party representing fifty percent (50%) of the voting stock of such party provided however, that the acquisition of About by Primedia shall not be grounds for ..."
Shown quotes of this type:
- "13.3 Either party may terminate immediately upon written notice if the other party (i) ceases to function as a going concern or to conduct operations in the normal course of business; (ii) has a petition filed against it under any state or federal bankruptcy law which petition has not been dismissed or set aside within ninety (90) days of its ..."
- "15.6 Neither party may assign the Agreement without the written consent of the other party, which consent shall not be unreasonably withheld or delayed, except that either party may assign the Agreement without obtaining the consent of the other party to an affiliate or successor by way of purchase, merger, consolidation or similar transaction, subject to the requirement that the ..."

Pattern: quote over 150 words (175): it is the labeled clause (174 words) with its section number.

### FEDERATEDGOVERNMENTINCOMESECURITIESINC_04_28_2020-EX-99.SERV AGREE-SERVICES AGREEMENT_POWEROF | Anti-Assignment

Contract: FEDERATEDGOVERNMENTINCOMESECURITIESINC_04_28_2020-EX-99.SERV AGREE-SERVICES AGREEMENT_POWEROF
Clause type: Anti-Assignment
Labeled span: "This Limited Power of Attorney shall bind and benefit the respective successors and assigns of the Adviser and FASC; provided, however, that FASC shall have no power or authority hereunder to appoint a successor or substitute attorney in fact for the Adviser or any Fund."
Shown quotes of this type: no quote of this type

Pattern: no quote of this type. The label opens as a successors and assigns sentence, a kind the prompt lists under "Not this type", and adds a limit on appointing a substitute attorney.

### GSITECHNOLOGYINC_11_16_2009-EX-10.2-INTELLECTUAL PROPERTY AGREEMENT between SONY ELECTRONICS INC. and GSI TECHNOLOGY, INC. | Change of Control

Contract: GSITECHNOLOGYINC_11_16_2009-EX-10.2-INTELLECTUAL PROPERTY AGREEMENT between SONY ELECTRONICS INC. and GSI TECHNOLOGY, INC.
Clause type: Change of Control
Labeled span: "Notwithstanding the foregoing, a Party may transfer or assign its rights under this IP Agreement in connection with a merger, acquisition or sale of all or substantially all of its assets, on condition that it provides the"
Shown quotes of this type: no quote of this type

Pattern: labeled clause quoted, dropped by the word for word check: a page number sits inside the clause and the model left it out.

### HALITRON,INC_03_01_2005-EX-10.15-SPONSORSHIP AND DEVELOPMENT AGREEMENT | Anti-Assignment

Contract: HALITRON,INC_03_01_2005-EX-10.15-SPONSORSHIP AND DEVELOPMENT AGREEMENT
Clause type: Anti-Assignment
Labeled span: "Except with Smith's prior written approval, this Agreement may not be assigned by TDA: (i) in connection with a merger, a sale of all or substantially all of the assets of TDA or other similar corporate reorganization, or the sale of substantially all of TDA's rights to all of its Golf Instruction Related Products; or (ii) to"
Shown quotes of this type: no quote of this type

Pattern: labeled clause quoted, dropped by the word for word check: a page number sits inside the clause and the model left it out.

### HALITRON,INC_03_01_2005-EX-10.15-SPONSORSHIP AND DEVELOPMENT AGREEMENT | Change of Control

Contract: HALITRON,INC_03_01_2005-EX-10.15-SPONSORSHIP AND DEVELOPMENT AGREEMENT
Clause type: Change of Control
Labeled span: "Except with Smith's prior written approval, this Agreement may not be assigned by TDA: (i) in connection with a merger, a sale of all or substantially all of the assets of TDA or other similar corporate reorganization, or the sale of substantially all of TDA's rights to all of its Golf Instruction Related Products; or (ii) to"
Shown quotes of this type: no quote of this type

Pattern: labeled clause quoted, dropped by the word for word check: a page number sits inside the clause and the model left it out.

### IMPCOTECHNOLOGIESINC_04_15_2003-EX-10.65-JOINT VENTURE AGREEMENT | Non-Compete

Contract: IMPCOTECHNOLOGIESINC_04_15_2003-EX-10.65-JOINT VENTURE AGREEMENT
Clause type: Non-Compete
Labeled span: "MINDA/MIL, since it will have access to the Technical Know-How which it would not have had otherwise, expressly agree that: (a) during the term of the Agreement, and thereafter for a period of five (5) years after the termination of the Agreement (such termination being termination by IMPCO due to default by MINDA/MIL), MIL/MINDA shall not, directly or indirectly, either alone or collectively or through any of its associates, affiliates, including subsidiaries or any entity owned or controlled by it enter into another joint venture agreement or marketing/distribution agreement with any company or persons in respect 15 of the marketing and sale of goods similar to the Products in the Territory. by using the Technical Know-How"
Shown quotes of this type:
- "14.1 IMPCO expressly agrees that during the existence of this Agreement, IMPCO shall not enter into any other Joint Venture Agreement or Marketing/Distribution Agreement, with any company or person(s) in the Territory with respect to the Products."

Pattern: labeled clause quoted, dropped by the word for word check: a page number sits inside the clause. The shown quote is the sentence before the label, the same restriction on the other party; it reads like a non-compete and has no label: for a lawyer.

### INGEVITYCORP_05_16_2016-EX-10.5-INTELLECTUAL PROPERTY AGREEMENT | Change of Control

Contract: INGEVITYCORP_05_16_2016-EX-10.5-INTELLECTUAL PROPERTY AGREEMENT
Clause type: Change of Control
Labeled span: "If Parent enters an agreement to transfer the license granted to it under this Section 3.1 in connection with any sale or transfer of a Parent business, then SpinCo and members of the SpinCo Group shall be made third party beneficiaries under such transfer agreement to enforce breaches of the license"
Shown quotes of this type: no quote of this type

Pattern: no quote of this type. The label makes the other party a third party beneficiary when the license moves with the sale of a business.

### IntegrityMediaInc_20010329_10-K405_EX-10.17_2373875_EX-10.17_Co-Branding Agreement | Anti-Assignment

Contract: IntegrityMediaInc_20010329_10-K405_EX-10.17_2373875_EX-10.17_Co-Branding Agreement
Clause type: Anti-Assignment
Labeled span: "Either party may, at its election, assign this Agreement or any of its rights or delegate any of its obligations hereunder, in whole or in part, to any person, firm or corporation owning or acquiring all or a substantial portion of its assets, to any person, firm or corporation that is related to it as an affiliate,"
Shown quotes of this type: no quote of this type

Pattern: labeled clause quoted, dropped by the word for word check: a page number and a filing footer sit inside the clause.

### PHLVARIABLEINSURANCECOCT_08_17_2009-EX-10.1-STRATEGIC ALLIANCE AGREEMENT | Change of Control

Contract: PHLVARIABLEINSURANCECOCT_08_17_2009-EX-10.1-STRATEGIC ALLIANCE AGREEMENT
Clause type: Change of Control
Labeled span: "No Party shall assign this Agreement or any rights or obligations hereunder or, except as expressly set forth in the Agreement with respect to the PHL Services and Investors Capital Services, delegate any of their respective duties and obligations hereunder, without the prior written consent of the other Parties, which, in view of the unique and specialized nature of each Party's obligations hereunder, may be declined by any Investors Capital Party on the one hand or any PHL Party, on the other hand, as the case may be, for any reason. Any attempted assignment or delegation in violation of this Section shall be void. A Change of Control, as defined below, shall be considered an assignment under this Section 16.01 ..."
Shown quotes of this type:
- "1.11 Change of Control. The term shall have the meaning set forth in Section 16.01.2."
- "16.01.1 Assignment. This Agreement shall be binding on and shall inure to the benefit of the respective successors and assigns of the Parties except as otherwise provided in this Agreement. No Party shall assign this Agreement or any rights or obligations hereunder or, except as expressly set forth in the Agreement with respect to the PHL Services and Investors Capital ..."

Pattern: quote over 150 words (156): it holds the whole labeled clause (126 words) and the successors sentence before it. The other quote points to a definition.

### TEARDROPGOLFCO_10_23_1996-EX-10.12-ENDORSEMENT AGREEMENT | Anti-Assignment

Contract: TEARDROPGOLFCO_10_23_1996-EX-10.12-ENDORSEMENT AGREEMENT
Clause type: Anti-Assignment
Labeled span: "Neither TPC nor Consolidated Artists shall have any right to grant sublicenses hereunder or to otherwise"
Shown quotes of this type: no quote of this type

Pattern: labeled clause quoted, dropped by the word for word check: a page number sits inside the clause and the model left it out.

### TRICITYBANKSHARESCORP_05_15_1998-EX-10-OUTSOURCING AGREEMENT | Anti-Assignment

Contract: TRICITYBANKSHARESCORP_05_15_1998-EX-10-OUTSOURCING AGREEMENT
Clause type: Anti-Assignment
Labeled span: "This Agreement may not be assigned by either party, by operation of law or otherwise, without the prior written consent of the other party, which consent shall not be unreasonably withheld, provided that (a) M&I's consent need not be obtained in connection with the assignment of this Agreement pursuant to a merger in which Customer is a party and as a result of which the surviving corporation becomes an Affiliate of another bank holding company, bank, savings and loan association or other financial institution having a capital and surplus of at least $100,000,000 so long as the provisions of Section 21.11 are complied with and (b) M&I may freely assign this Agreement (i) in connection with a merger, corporate reorganization ..."
Shown quotes of this type:
- "This Agreement may not be assigned by either party, by operation of law or otherwise, without the prior written consent of the other party, which consent shall not be unreasonably withheld, provided that (a) M&I's consent need not be obtained in connection with the assignment of this Agreement pursuant to a merger in which Customer is a party and as ..."

Pattern: quote over 150 words (156): it is the labeled clause itself, which is 156 words long.

### ThriventVariableInsuranceAccountB_20190701_N-6_EX-99.D(IV)_11720968_EX-99.D(IV)_Endorsement Agreement | Anti-Assignment

Contract: ThriventVariableInsuranceAccountB_20190701_N-6_EX-99.D(IV)_11720968_EX-99.D(IV)_Endorsement Agreement
Clause type: Anti-Assignment
Labeled span: "Society membership rights and privileges cannot be transferred or assigned."
Shown quotes of this type:
- "You may transfer ownership of this contract in accordance with our bylaws."

Pattern: the model quoted the sentence next to the label (a right to transfer ownership of the policy).

### VALENCETECHNOLOGYINC_02_14_2003-EX-10-JOINT VENTURE CONTRACT | Non-Compete

Contract: VALENCETECHNOLOGYINC_02_14_2003-EX-10-JOINT VENTURE CONTRACT
Clause type: Non-Compete
Labeled span: "Party B and its Affiliates guarantee that following the Effective Date of this Contract, it will not further transfer to any Third Party: i) the proprietary technology for production of Powder (as defined below) to be made into Batteries (as defined below) or ii) the proprietary technology for production of Batteries that use the Bellcore configuration."
Shown quotes of this type:
- "Both Party A and Party B agree that they will not compete with the Joint Venture Company or with each other utilizing knowledge or expertise or production capabilities gained from the Joint Venture Company or gained from the Parties' respective technology contributions thereof."
- "The CEO, Deputy CEO and all other Management Personnel shall perform their duties on a full-time basis and shall not concurrently serve as a manager, an employee or a consultant of any other company or enterprise, nor shall they serve as a director of, or hold any interest in, any company or enterprise that competes with the Joint Venture Company."

Pattern: the model quoted two other sentences of the contract; the label is a ban on transferring technology to third parties. The first quote (no competing with the joint venture) reads like a non-compete and has no label: for a lawyer.

### WASTE2ENERGYHOLDINGS,INC_06_03_2010-EX-10.2-STRATEGIC ALLIANCE AGREEMENT | Non-Compete

Contract: WASTE2ENERGYHOLDINGS,INC_06_03_2010-EX-10.2-STRATEGIC ALLIANCE AGREEMENT
Clause type: Non-Compete
Labeled span: "W2E agrees not to engage in business dealings, discussions, or otherwise work directly with any third parties introduced to W2E through SHBV, or to exploit any pre-existing relationship of SHBV with any third party that has been represented to W2E by SHBV, without the prior consent and/or direct participation of SHBV."
Shown quotes of this type:
- "Each Party agrees that during the Term of this Agreement and for a period of six (6) months thereafter it shall not, without the prior written consent of the other Party, either on its own account or through its employees or agents or otherwise or on behalf of any other person, firm, company or other organisation and other than by ..."

Pattern: the model quoted the sentence next to the label (a ban on soliciting the other party's staff or clients); the label is the clause after it, on third parties introduced by the other party.

### WESTERN COPPER - NON-COMPETITION AGREEMENT | Non-Compete

Contract: WESTERN COPPER - NON-COMPETITION AGREEMENT
Clause type: Non-Compete
Labeled span: "Western Copper covenants and agrees with Glamis that, for a period of 2 years after the Effective Date, it will not, directly or indirectly, either individually or in partnership or jointly or in conjunction with any Person, which will include being a principal, agent, shareholder, or advisor of such Person or in any other manner whatsoever, (a) carry on or be engaged in Mining Activities, or"
Shown quotes of this type: no quote of this type

Pattern: labeled clause quoted, dropped by the word for word check: a page number and a document code sit inside the clause.

## Shown quotes that match no label

### AIRSPANNETWORKSINC_04_11_2000-EX-10.5-Distributor Agreement | Non-Compete

Contract: AIRSPANNETWORKSINC_04_11_2000-EX-10.5-Distributor Agreement
Clause type: Non-Compete
Quote: "Distributor shall not adopt or use any Trademark or product name which may be confusingly similar to any Airspan Trademark."
Contract has a label of this type: yes
First labeled span: "During the term of this Agreement, and for a period of three (3) months following the expiration or termination of this Agreement, Distributor agrees that neither it nor any organization or entity controlled or directed by it will, without Airspan's prior, written consent, represent a manufacturer or supplier of products similar in design or performance to or which are of ..."

Pattern: another kind of clause: a trademark use rule.

### AMBASSADOREYEWEARGROUPINC_11_17_1997-EX-10.28-ENDORSEMENT AGREEMENT | Anti-Assignment

Contract: AMBASSADOREYEWEARGROUPINC_11_17_1997-EX-10.28-ENDORSEMENT AGREEMENT
Clause type: Anti-Assignment
Quote: "It is agreed that nothing contained in this Agreement shall be construed as an assignment or grant to Diplomat of any right, title or interest in or to KI's name, it being understood that all rights relating thereto are reserved by KI, Inc., except for the license hereunder to Diplomat of the right to use and utilize KI's name only as specifically and expressly provided in this Agreement."
Contract has a label of this type: yes
First labeled span: "This Agreement and all rights and duties hereunder are personal to Diplomat and shall not, without the written consent of KI, Inc., be assigned, mortgaged, sublicensed or otherwise encumbered by Diplomat or by operation of law."

Pattern: another kind of clause: a reservation of rights in a name; "assignment" here means a grant of rights.

### AMBASSADOREYEWEARGROUPINC_11_17_1997-EX-10.28-ENDORSEMENT AGREEMENT | Anti-Assignment

Contract: AMBASSADOREYEWEARGROUPINC_11_17_1997-EX-10.28-ENDORSEMENT AGREEMENT
Clause type: Anti-Assignment
Quote: "In the event this license is so terminated, Diplomat, its receivers, representatives, trustees, agents, administrators, successors and/or assigns shall have no right to sell, exploit or in any way deal with or in any of the products covered by this Agreement, or any carton, container, packing or wrapping material, advertising, promotional or display material pertaining thereto, except with and under the special consent and instructions of KI, Inc. in writing, which they shall be obligated to follow."
Contract has a label of this type: yes
First labeled span: "This Agreement and all rights and duties hereunder are personal to Diplomat and shall not, without the written consent of KI, Inc., be assigned, mortgaged, sublicensed or otherwise encumbered by Diplomat or by operation of law."

Pattern: another kind of clause: a ban on selling the products after termination; it names successors and assigns.

### BerkshireHillsBancorpInc_20120809_10-Q_EX-10.16_7708169_EX-10.16_Endorsement Agreement | Anti-Assignment

Contract: BerkshireHillsBancorpInc_20120809_10-Q_EX-10.16_7708169_EX-10.16_Endorsement Agreement
Clause type: Anti-Assignment
Quote: "The License Rights are exclusive to Berkshire and may not be assigned or in any way conveyed by Berkshire without Auriemma's express written consent, except in the event of a merger by Berkshire with another entity offering Banking Services."
Contract has a label of this type: yes
First labeled span: "Berkshire may not assign this Agreement, in whole or in part, without Auriemma's written consent."

Pattern: for a lawyer: consent is needed to assign the license rights, with a merger exception. The sentence carries an Exclusivity label and no Anti-Assignment label.

### CHERRYHILLMORTGAGEINVESTMENTCORP_09_26_2013-EX-10.1-Strategic Alliance Agreement | Anti-Assignment

Contract: CHERRYHILLMORTGAGEINVESTMENTCORP_09_26_2013-EX-10.1-Strategic Alliance Agreement
Clause type: Anti-Assignment
Quote: "(iv) No consents, waivers or approvals of, or filings or registrations with, any Governmental Entity are necessary, and no consents, waivers or approvals of, or filings or registrations by Freedom Mortgage with, any other third parties are necessary, in connection with the execution and delivery of this Agreement by Freedom Mortgage, and the completion by Freedom Mortgage of the Transactions."
Contract has a label of this type: yes
First labeled span: "This Agreement shall be binding upon and shall inure to the benefit of the Parties and their respective successors and permitted assigns; provided, however, that neither this Agreement nor any of the rights, interests or obligations hereunder shall be assigned by any Party without the prior written consent of the other Party."

Pattern: another kind of clause: a representation that no consents are needed to sign the agreement.

### Columbia Laboratories, (Bermuda) Ltd. - AMEND NO. 2 TO MANUFACTURING AND SUPPLY AGREEMENT | Anti-Assignment

Contract: Columbia Laboratories, (Bermuda) Ltd. - AMEND NO. 2 TO MANUFACTURING AND SUPPLY AGREEMENT
Clause type: Anti-Assignment
Quote: "Neither party shall, without the prior written consent (not to be unreasonably withheld or delayed) of the other party having been obtained, assign or transfer this Agreement to any person or entity, in whole or in part (and any attempt to do so shall be void), provided that, each party may assign or transfer this Agreement without such consent to any Affiliate or to any successor by merger of such party, or upon a sale or other transfer of all ..."
Contract has a label of this type: yes
First labeled span: "Neither party shall, without the prior written consent (not to be unreasonably withheld or delayed) of the other party having been obtained, assign or transfer this Agreement to any person or entity, in whole or in part (and any attempt to do so shall be void), provided that, each party may assign or transfer this Agreement without such consent to ..."

Pattern: quote over 150 words (176): it holds the whole labeled clause, so it cannot match.

### DRIVENDELIVERIES,INC_05_22_2020-EX-10.4-CONSULTING AGREEMENT | Exclusivity

Contract: DRIVENDELIVERIES,INC_05_22_2020-EX-10.4-CONSULTING AGREEMENT
Clause type: Exclusivity
Quote: "Without limiting the foregoing, Consultant shall not use or disclose any Company property, intellectual property rights, trade secrets or other proprietary know-how of the Company to invent, author, make, develop, design, or otherwise enable others to invent, author, make, develop, or design identical or substantially similar designs as those developed under this Agreement for any third party."
Contract has a label of this type: no

Pattern: another kind of clause: a confidentiality and IP use rule.

### DovaPharmaceuticalsInc_20181108_10-Q_EX-10.2_11414857_EX-10.2_Promotion Agreement | Non-Compete

Contract: DovaPharmaceuticalsInc_20181108_10-Q_EX-10.2_11414857_EX-10.2_Promotion Agreement
Clause type: Non-Compete
Quote: "10.1.9 it has the exclusive right to promote the Product in the Territory to the Target Professionals in the Specialty and the rights granted by it to Valeant hereunder do not conflict with any rights granted by Dova to any Third Party;"
Contract has a label of this type: yes
First labeled span: "[ ], neither Valeant nor its Affiliates shall, directly or indirectly, [ ] in the Territory other than the Product; provided that if the Agreement is terminated by Dova pursuant to [ ], then any Tail Period shall be immediately terminated if either Valeant or any of its Affiliates, directly or indirectly, [ ] in the Territory other than the ..."

Pattern: another kind of clause: a representation that names Dova's own exclusive right.

### GOOSEHEADINSURANCE,INC_04_02_2018-EX-10.6-Franchise Agreement | Change of Control

Contract: GOOSEHEADINSURANCE,INC_04_02_2018-EX-10.6-Franchise Agreement
Clause type: Change of Control
Quote: "16.9 Bankruptcy Issues. If you or any person holding any interest (direct or indirect) in you become a debtor in a proceeding under the U.S. Bankruptcy Code or any similar law in the U.S. or elsewhere, it is the parties' understanding and agreement that any transfer of you, your obligations, and/or rights under this Agreement, any material assets of yours, and/or Page 42 of 80 any indirect or direct interest in you will be subject to all of the terms ..."
Contract has a label of this type: yes
First labeled span: "You represent and warrant to us, and agree, that your owners are accurately set forth on Exhibit C to this Agreement, and you also agree not to permit the identity of those owners, or their respective interests in you, to change without complying with this Agreement."

Pattern: another kind of clause: a bankruptcy clause that applies the transfer rules of Section 16.

### GOOSEHEADINSURANCE,INC_04_02_2018-EX-10.6-Franchise Agreement | Change of Control

Contract: GOOSEHEADINSURANCE,INC_04_02_2018-EX-10.6-Franchise Agreement
Clause type: Change of Control
Quote: "19.3 Covenant Not to Compete or Engage in Injurious Conduct. Accordingly, you covenant and agree that, during the term of this Agreement and for a continuous period of two (2) years after the expiration or termination of this Agreement, and/or a transfer as contemplated in Section 16 above, you will not directly, indirectly, for yourself, or through, on behalf of, or in conjunction with any party, in any manner whatsoever, do any of the following:"
Contract has a label of this type: yes
First labeled span: "You represent and warrant to us, and agree, that your owners are accurately set forth on Exhibit C to this Agreement, and you also agree not to permit the identity of those owners, or their respective interests in you, to change without complying with this Agreement."

Pattern: a clause of another of the four types: the non-compete covenant, which carries the Non-Compete label; it names a transfer.

### GOOSEHEADINSURANCE,INC_04_02_2018-EX-10.6-Franchise Agreement | Exclusivity

Contract: GOOSEHEADINSURANCE,INC_04_02_2018-EX-10.6-Franchise Agreement
Clause type: Exclusivity
Quote: "You agree not to co-brand or permit any other business to operate at the Approved Location without our written consent."
Contract has a label of this type: no

Pattern: for a lawyer: a ban on co-branding or letting another business operate at the location. This contract has no Exclusivity label.

### GOOSEHEADINSURANCE,INC_04_02_2018-EX-10.6-Franchise Agreement | Non-Compete

Contract: GOOSEHEADINSURANCE,INC_04_02_2018-EX-10.6-Franchise Agreement
Clause type: Non-Compete
Quote: "Your Operating Principal, and all of your trainees, Managers, and Producers must sign and deliver to us a personal covenant of confidentiality, an in-term non-competition agreement, and a post-term non-competition agreement in substantially the form of Exhibit F to this Agreement."
Contract has a label of this type: yes
First labeled span: "Accordingly, you covenant and agree that, during the term of this Agreement and for a continuous period of two (2) years after the expiration or termination of this Agreement, and/or a transfer as contemplated in Section 16 above, you will not directly, indirectly, for yourself, or through, on behalf of, or in conjunction with any party, in any manner whatsoever, ..."

Pattern: another kind of clause: a duty to get non-compete agreements from staff; the restriction itself is in an exhibit.

### IMPCOTECHNOLOGIESINC_04_15_2003-EX-10.65-JOINT VENTURE AGREEMENT | Change of Control

Contract: IMPCOTECHNOLOGIESINC_04_15_2003-EX-10.65-JOINT VENTURE AGREEMENT
Clause type: Change of Control
Quote: "In the event that during the term of this Agreement, there is the acquisition of an interest in MINDA/MIL, or in this Agreement by a government official, MIL/MINDA agrees to make immediate disclosure to IMPCO and agrees that this Agreement may become subject to immediate termination."
Contract has a label of this type: no

Pattern: for a lawyer: a termination right if a government official acquires an interest in the party (in the anti-corruption section). This contract has no Change of Control label.

### N2KINC_10_16_1997-EX-10.16-SPONSORSHIP AGREEMENT | Exclusivity

Contract: N2KINC_10_16_1997-EX-10.16-SPONSORSHIP AGREEMENT
Clause type: Exclusivity
Quote: "Excite will negotiate exclusively with Sponsor for the next [ ] in good faith effort to negotiate and execute a written sponsorship renewal agreement."
Contract has a label of this type: yes
First labeled span: "Sponsor will be the exclusive retail music store sponsor of the Excite Site and the Excite Broadcast Pages."

Pattern: for a lawyer: an exclusive negotiation period for the renewal. The Exclusivity label of this contract is another sentence.

### PAXMEDICA,INC_07_02_2020-EX-10.12-Master Service Agreement | Exclusivity

Contract: PAXMEDICA,INC_07_02_2020-EX-10.12-Master Service Agreement
Clause type: Exclusivity
Quote: "CRO may not subcontract any parts of the Services to a third party without the prior written approval of Client, which approval shall not unreasonably be withheld."
Contract has a label of this type: no

Pattern: a clause of another of the four types: subcontracting needs consent; the sentence carries the Anti-Assignment label.

### PcquoteComInc_19990721_S-1A_EX-10.11_6377149_EX-10.11_Co-Branding Agreement1 | Anti-Assignment

Contract: PcquoteComInc_19990721_S-1A_EX-10.11_6377149_EX-10.11_Co-Branding Agreement1
Clause type: Anti-Assignment
Quote: "A. ABW hereby agrees to defend, indemnify and hold harmless PCQ, its employees, agents, successors and assigns, harmless, including reasonable attorney's fees, from and against any of the following:"
Contract has a label of this type: yes
First labeled span: "This Agreement or any rights or obligations granted hereunder may not be assigned by ABW without the prior written consent of PCQ."

Pattern: another kind of clause: an indemnity that names successors and assigns.

### RitterPharmaceuticalsInc_20200313_S-4A_EX-10.54_12055220_EX-10.54_Development Agreement | Non-Compete

Contract: RitterPharmaceuticalsInc_20200313_S-4A_EX-10.54_12055220_EX-10.54_Development Agreement
Clause type: Non-Compete
Quote: "However, Qualigen shall not engage any distributors (whether exclusive or non-exclusive) other than Sekisui for the Qualigen Retained Customers."
Contract has a label of this type: no

Pattern: for a lawyer: Qualigen may use no distributor other than Sekisui for these customers. This contract has no Non-Compete label, and the sentence has no label of the other three types.

### SigaTechnologiesInc_20190603_8-K_EX-10.1_11695818_EX-10.1_Promotion Agreement | Non-Compete

Contract: SigaTechnologiesInc_20190603_8-K_EX-10.1_11695818_EX-10.1_Promotion Agreement
Clause type: Non-Compete
Quote: "Except as otherwise set forth in Section 2.3 with respect to Competing Products, nothing in this Agreement shall limit or restrict the right of MMT or its Affiliates to develop, make regulatory filings, obtain regulatory approvals with respect to, or to Commercialize any product that is not the Product or, with respect to MMT only, a Competing Product or to engage in any business or other activity."
Contract has a label of this type: yes
First labeled span: "During the Term, MMT shall not Commercialize in any manner any Competing Product in the Field in any country in the Territory; provided, however, the Parties hereby acknowledge that the restrictions set forth in this Section 2.3 shall not apply to any Affiliates of MMT (including Pfizer)."

Pattern: a kind the prompt lists under "Not this type": nothing in the agreement limits MMT's right to compete.

### SoupmanInc_20150814_8-K_EX-10.1_9230148_EX-10.1_Franchise Agreement1 | Anti-Assignment

Contract: SoupmanInc_20150814_8-K_EX-10.1_9230148_EX-10.1_Franchise Agreement1
Clause type: Anti-Assignment
Quote: "12.2 Transfer by You"
Contract has a label of this type: yes
First labeled span: "You acknowledge and agree that the franchise granted to you hereunder is non-exclusive and is only for one (1) Master Territory; that you are not granted any area, market, or protected territorial rights other than as expressly provided in Section 1.1 of this Agreement; and that you shall not have the right to sublicense, sublease, subcontract or enter into any ..."

Pattern: a heading from the table of contents.

### XinhuaSportsEntertainmentLtd_20070221_F-1_EX-99.4_645553_EX-99.4_Content License Agreement | Non-Compete

Contract: XinhuaSportsEntertainmentLtd_20070221_F-1_EX-99.4_645553_EX-99.4_Content License Agreement
Clause type: Non-Compete
Quote: "2.6 XFN and/or its Affiliates are entitled to publish or distribute content of any third party where such content is similar to or competitive with the Content."
Contract has a label of this type: no

Pattern: another kind of clause: a party's right to publish competing content.
