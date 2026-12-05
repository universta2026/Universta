import os
"""Generates backend/sql/seed_subject_content_by_country.sql
Country-specific about / why / university blocks for the 30 subject pages of 10 countries.
Rows go in subject_sections with country_id set (specialization_id and study_level_id empty)."""
import uuid, html

NS = uuid.UUID("5d0c1b7e-3a52-4c1e-9a54-6b0f4f2f7a10")

# subject slug -> (short name, tags used to pick universities, group for the highlight sentence)
SUBJ = {
 "agriculture-environmental-sciences": ("Agriculture & Environmental Sciences", "GV", "sci"),
 "architecture-built-environment": ("Architecture & the Built Environment", "W", "arts"),
 "arts-humanities-social-sciences": ("Arts, Humanities & Social Sciences", "QYP", "arts"),
 "business-management": ("Business & Management", "B", "biz"),
 "computing-information-technology": ("Computing & IT", "C", "tech"),
 "education-pgce-teaching": ("Education & Teaching", "U", "law"),
 "engineering": ("Engineering", "E", "tech"),
 "science": ("Science", "KVS", "sci"),
 "creative-arts-design-communication": ("Creative Arts, Design & Communication", "DJ", "arts"),
 "communication-media-journalism": ("Communication, Media & Journalism", "JD", "arts"),
 "health-medicine-veterinary-studies": ("Health, Medicine & Veterinary Studies", "XV", "health"),
 "law": ("Law", "L", "law"),
 "hospitality-tourism-events": ("Hospitality, Tourism & Events", "H", "biz"),
 "sports-exercise": ("Sports & Exercise", "Z", "health"),
 "psychology-behavioural-sciences": ("Psychology & Behavioural Sciences", "Y", "health"),
 "fashion-textiles": ("Fashion & Textiles", "oD", "arts"),
 "hospitality-culinary-food": ("Hospitality, Culinary & Food", "H", "biz"),
 "aviation-aerospace": ("Aviation & Aerospace", "A", "tech"),
 "maritime-shipping": ("Maritime & Shipping", "M", "tech"),
 "media-entertainment-gaming": ("Media, Entertainment & Gaming", "DJC", "arts"),
 "public-policy-government-international-studies": ("Public Policy, Government & International Studies", "PL", "law"),
 "economics-finance": ("Economics & Finance", "FB", "biz"),
 "mathematics-statistics": ("Mathematics & Statistics", "SC", "sci"),
 "biological-life-sciences": ("Biological & Life Sciences", "VK", "health"),
 "pharmaceutical-pharmaceutical-sciences": ("Pharmacy & Pharmaceutical Sciences", "RXV", "health"),
 "social-work-community-services": ("Social Work & Community Services", "YU", "law"),
 "transport-logistics": ("Transport & Logistics", "TMB", "biz"),
 "energy-oil-gas": ("Energy, Oil & Gas", "NE", "tech"),
 "security-defence-emergency-management": ("Security, Defence & Emergency Management", "gP", "law"),
 "emerging-interdisciplinary-subjects": ("Emerging & Interdisciplinary Subjects", "ICS", "tech"),
}

# Each country: slug, name, "the" form, facts, group highlights, universities (name, city, url, tags)
C = {}

C["united-kingdom"] = dict(
 name="the United Kingdom", short="UK",
 degree="Bachelor's degrees usually take 3 years (4 in Scotland) and most Master's degrees take just 1 year, so you finish sooner and spend less on living costs.",
 cost="International tuition is typically about £15,000-£38,000 a year depending on the course (clinical and some lab-based degrees cost more), plus roughly £1,000-£1,500 a month for living costs (London is higher).",
 visa="You apply for a Student visa through a licensed sponsor. You can usually work up to 20 hours a week in term time, and the Graduate Route lets eligible graduates stay and work for a limited period after the degree (currently 2 years, with a shorter period announced for future applicants, so check GOV.UK).",
 intake="The main intake is September; some universities also run January and spring starts. UCAS handles most undergraduate applications.",
 hl=dict(tech="The UK has a long record in engineering and computing research, and many degrees include industry placements and professional accreditation.",
         biz="UK business schools are well connected to London's finance, consulting and creative industries, and one-year Master's degrees are common.",
         health="UK universities pair teaching with NHS and research hospital links, and have a strong tradition in health, psychology and life-science research.",
         arts="Studios, museums and publishers in London and other cities give arts, design and humanities students strong industry contact.",
         law="UK degrees are widely recognised, and policy, law and education programmes are taught by active researchers and practitioners.",
         sci="Research-led teaching, well-equipped labs and long-standing scientific institutions give science students strong grounding."),
 unis=[
  ("University of Oxford","Oxford","https://www.ox.ac.uk","KVXLQFYCSUP"),
  ("University of Cambridge","Cambridge","https://www.cam.ac.uk","EKCSXVQLF"),
  ("Imperial College London","London","https://www.imperial.ac.uk","ECSKXVBAN"),
  ("University College London (UCL)","London","https://www.ucl.ac.uk","WECXQUYKLPD"),
  ("London School of Economics (LSE)","London","https://www.lse.ac.uk","FBLPYQS"),
  ("University of Edinburgh","Edinburgh","https://www.ed.ac.uk","CSKVXQLUYGPE"),
  ("University of Manchester","Manchester","https://www.manchester.ac.uk","EBXKCWANFR"),
  ("King's College London","London","https://www.kcl.ac.uk","XLPQRYUVg"),
  ("University of Warwick","Coventry","https://warwick.ac.uk","BFCSEQY"),
  ("Loughborough University","Loughborough","https://www.lboro.ac.uk","ZEDBTW"),
  ("Cranfield University","Cranfield","https://www.cranfield.ac.uk","AENTPMGg"),
  ("University of the Arts London","London","https://www.arts.ac.uk","DJQo"),
  ("University of Southampton","Southampton","https://www.southampton.ac.uk","MECVK"),
  ("University of Glasgow","Glasgow","https://www.gla.ac.uk","EMXVUQL"),
  ("University of Surrey","Guildford","https://www.surrey.ac.uk","HBEC"),
  ("University of Nottingham","Nottingham","https://www.nottingham.ac.uk","RXGE"),
  ("University of Reading","Reading","https://www.reading.ac.uk","GVB"),
 ])

C["canada"] = dict(
 name="Canada", short="Canada",
 degree="Bachelor's degrees usually take 4 years (3 at some colleges), Master's degrees 1-2 years, and many programmes offer paid co-op terms with employers.",
 cost="International tuition is commonly about CA$15,000-CA$40,000 a year (more for medicine and some professional degrees), with living costs of roughly CA$15,000-CA$25,000 a year depending on the city.",
 visa="You need a study permit, and under the current cap system most applicants also need a provincial attestation letter. International students can work off campus for a limited number of hours a week, and a Post-Graduation Work Permit may be available after eligible programmes (check IRCC for current field-of-study rules).",
 intake="Most programmes start in September, with many also starting in January and some in May.",
 hl=dict(tech="Canada has strong engineering and computing schools, with co-op programmes that put you in paid technical roles before you graduate.",
         biz="Canadian business degrees often include co-op or internship terms, and cities like Toronto, Vancouver and Montreal give access to finance, tech and resources sectors.",
         health="Canadian universities are research-intensive in medicine and the life sciences, with teaching hospitals and public health institutions attached.",
         arts="Canada's bilingual and multicultural cities, film and design industries, and publicly funded arts institutions support creative and humanities study.",
         law="Canada's legal, education and public-service systems are internationally respected, and programmes link closely to practice.",
         sci="Canada's research universities and natural-resource sectors give science students a mix of lab work and field experience."),
 unis=[
  ("University of Toronto","Toronto","https://www.utoronto.ca","ECSKXVLBQUYW"),
  ("University of British Columbia","Vancouver","https://www.ubc.ca","ECKVXBLGUYW"),
  ("McGill University","Montreal","https://www.mcgill.ca","XKELBQUYVG"),
  ("University of Waterloo","Waterloo","https://uwaterloo.ca","ECSIA"),
  ("University of Alberta","Edmonton","https://www.ualberta.ca","ENGVXK"),
  ("University of Calgary","Calgary","https://www.ucalgary.ca","NEXVGW"),
  ("McMaster University","Hamilton","https://www.mcmaster.ca","XEVKB"),
  ("Queen's University","Kingston","https://www.queensu.ca","EBLX"),
  ("Simon Fraser University","Burnaby","https://www.sfu.ca","CSBDJ"),
  ("Western University","London, Ontario","https://www.uwo.ca","BLXEJ"),
  ("Dalhousie University","Halifax","https://www.dal.ca","MVGXLK"),
  ("Memorial University of Newfoundland","St. John's","https://www.mun.ca","MNE"),
  ("York University","Toronto","https://www.yorku.ca","LBQDJ"),
  ("George Brown College","Toronto","https://www.georgebrown.ca","HD"),
  ("Humber College","Toronto","https://humber.ca","DJH"),
  ("Centennial College","Toronto","https://www.centennialcollege.ca","ATE"),
  ("British Columbia Institute of Technology (BCIT)","Burnaby","https://www.bcit.ca","ETW"),
  ("Niagara College","Niagara-on-the-Lake","https://www.niagaracollege.ca","HG"),
 ])

C["australia"] = dict(
 name="Australia", short="Australia",
 degree="Bachelor's degrees usually take 3 years (4 with honours), Master's degrees 1.5-2 years, and many courses include work-integrated learning.",
 cost="International tuition typically runs about A$20,000-A$50,000 a year depending on the field, plus living costs of around A$25,000-A$35,000 a year (the visa also sets a minimum funds requirement).",
 visa="You apply for a Student visa (subclass 500) with a Genuine Student assessment, and you can work a limited number of hours per fortnight during study. The Temporary Graduate visa (subclass 485) may let you stay and work after graduating; rules and fees change, so check the Department of Home Affairs.",
 intake="The two main intakes are February/March and July, and some universities add a November start.",
 hl=dict(tech="Australian engineering and IT degrees are professionally accredited, and the mining, energy, aerospace and tech sectors offer relevant industry links.",
         biz="Australian business and finance degrees connect to Sydney and Melbourne's banking, consulting and Asia-Pacific trade sectors.",
         health="Australia has strong clinical and research programmes in medicine, nursing, sport and veterinary science, with extensive placement hospitals and clinics.",
         arts="Design, media and arts programmes take advantage of Australia's creative cities, festivals and film and gaming industries.",
         law="Australian law, education and policy degrees are recognised internationally and include supervised practice and placement components.",
         sci="Australia's environment, marine and agricultural research gives science students unusual field and lab opportunities."),
 unis=[
  ("University of Melbourne","Melbourne","https://www.unimelb.edu.au","KVXLQUWBFY"),
  ("University of Sydney","Sydney","https://www.sydney.edu.au","XVLWQBUGY"),
  ("UNSW Sydney","Sydney","https://www.unsw.edu.au","ECSWBFD"),
  ("Australian National University","Canberra","https://www.anu.edu.au","KPQSFLg"),
  ("Monash University","Melbourne","https://www.monash.edu","EXRBQDU"),
  ("University of Queensland","Brisbane","https://www.uq.edu.au","VGXZE"),
  ("University of Technology Sydney","Sydney","https://www.uts.edu.au","CEDJW"),
  ("RMIT University","Melbourne","https://www.rmit.edu.au","DWECAFo"),
  ("University of Adelaide","Adelaide","https://www.adelaide.edu.au","NEGV"),
  ("University of Western Australia","Perth","https://www.uwa.edu.au","NGVKM"),
  ("Curtin University","Perth","https://www.curtin.edu.au","NEC"),
  ("Griffith University","Brisbane / Gold Coast","https://www.griffith.edu.au","HDZ"),
  ("Swinburne University of Technology","Melbourne","https://www.swinburne.edu.au","AEICD"),
  ("University of Tasmania (Australian Maritime College)","Launceston / Hobart","https://www.utas.edu.au","MVG"),
  ("William Angliss Institute","Melbourne","https://www.angliss.edu.au","H"),
 ])

C["germany"] = dict(
 name="Germany", short="Germany",
 degree="Bachelor's degrees usually take 3 years and Master's degrees 2 years, and many Master's programmes are taught in English.",
 cost="Most public universities charge no tuition for international students (the exception is Baden-Württemberg, with fees of about €1,500 a semester for non-EU students), plus a semester contribution of roughly €150-€350. Living costs are about €900-€1,200 a month, and visa applicants must show funds, usually through a blocked account of roughly €11,900-€12,000 a year.",
 visa="Non-EU students apply for a national student visa and then a residence permit. You can work a limited number of days a year, and graduates may stay up to 18 months to look for a job related to their degree.",
 intake="There are two intakes: the winter semester (October) and the summer semester (April), with winter the main one and earlier application deadlines.",
 hl=dict(tech="Germany is known for engineering, automotive, aerospace and industrial technology, and technical universities work closely with companies such as Siemens, Bosch and Airbus.",
         biz="German business and economics programmes connect to Europe's largest economy, with strong Mittelstand, banking and logistics sectors.",
         health="German medicine, life-science and psychology programmes benefit from large research institutes and a heavily funded science system.",
         arts="Design, architecture and humanities schools such as those in Berlin, Weimar and Munich sit within a strong cultural and craft tradition.",
         law="German law, policy and education programmes are rigorous, and the country's central role in the EU gives policy students unusual access.",
         sci="Germany's Max Planck, Fraunhofer and Helmholtz institutes make it a strong destination for natural-science research."),
 unis=[
  ("Technical University of Munich (TUM)","Munich","https://www.tum.de","ECSKAI"),
  ("RWTH Aachen University","Aachen","https://www.rwth-aachen.de","ECNA"),
  ("Ludwig Maximilian University of Munich (LMU)","Munich","https://www.lmu.de","KXVQLYSFP"),
  ("Heidelberg University","Heidelberg","https://www.uni-heidelberg.de","XVKQL"),
  ("Technical University of Berlin","Berlin","https://www.tu.berlin","ECWNIT"),
  ("Humboldt University of Berlin","Berlin","https://www.hu-berlin.de","QKYPLF"),
  ("Karlsruhe Institute of Technology (KIT)","Karlsruhe","https://www.kit.edu","ECNK"),
  ("TU Dresden","Dresden","https://tu-dresden.de","ECWV"),
  ("University of Stuttgart","Stuttgart","https://www.uni-stuttgart.de","EAWC"),
  ("University of Mannheim","Mannheim","https://www.uni-mannheim.de","BFSY"),
  ("Hamburg University of Technology","Hamburg","https://www.tuhh.de","EMT"),
  ("Bauhaus-Universität Weimar","Weimar","https://www.uni-weimar.de","WD"),
  ("Freie Universität Berlin","Berlin","https://www.fu-berlin.de","PQYK"),
  ("Frankfurt School of Finance & Management","Frankfurt","https://www.frankfurt-school.de","FB"),
  ("IU International University of Applied Sciences","Multiple campuses","https://www.iu.org","HBT"),
 ])

C["ireland"] = dict(
 name="Ireland", short="Ireland",
 degree="Bachelor's degrees usually take 3-4 years and most Master's degrees 1 year, taught entirely in English.",
 cost="International tuition is typically about €10,000-€30,000 a year (clinical degrees cost more), plus living costs of roughly €12,000-€18,000 a year, with Dublin at the high end.",
 visa="Non-EU students register with immigration after arrival and can usually work 20 hours a week in term time and full-time in holidays. Under the Third Level Graduation Programme, eligible graduates can stay on for a period after the degree (a longer period after Master's level), so check the current rules.",
 intake="The main intake is September, with a smaller January intake for selected programmes.",
 hl=dict(tech="Ireland hosts the European headquarters of many global technology and pharmaceutical companies, so engineering and computing graduates have unusual employer access.",
         biz="Dublin's international financial services centre and multinational headquarters give business and finance students strong internship and career links.",
         health="Irish universities and the country's large pharmaceutical and medical-device sector give health and life-science students clinical and industry exposure.",
         arts="Ireland's literary, film and design tradition and its English-language teaching support humanities, media and creative study.",
         law="Irish law and public-policy graduates benefit from English common-law training and Ireland's place in the EU.",
         sci="Strong state funding for research and a large life-science industry support science study at many Irish universities."),
 unis=[
  ("Trinity College Dublin","Dublin","https://www.tcd.ie","KVXQLCSUYP"),
  ("University College Dublin (UCD)","Dublin","https://www.ucd.ie","BEVXWKGL"),
  ("University of Galway","Galway","https://www.universityofgalway.ie","EXVMC"),
  ("University College Cork (UCC)","Cork","https://www.ucc.ie","XGVEFKB"),
  ("Dublin City University (DCU)","Dublin","https://www.dcu.ie","CJBU"),
  ("University of Limerick","Limerick","https://www.ul.ie","ECZBA"),
  ("Technological University Dublin","Dublin","https://www.tudublin.ie","HWDE"),
  ("Maynooth University","Maynooth","https://www.maynoothuniversity.ie","CSQK"),
  ("Royal College of Surgeons in Ireland (RCSI)","Dublin","https://www.rcsi.com","XR"),
  ("National College of Art and Design (NCAD)","Dublin","https://www.ncad.ie","Do"),
 ])

C["france"] = dict(
 name="France", short="France",
 degree="Bachelor's degrees (licence) take 3 years and Master's degrees 2 years, with a growing number of programmes taught in English.",
 cost="Public universities charge international students about €2,900 a year for a bachelor's and €3,900 for a master's (with some exemptions), while business and private schools charge about €10,000-€30,000 or more. Living costs are roughly €900-€1,300 a month, with Paris at the high end.",
 visa="Most non-EU students apply through Campus France for a long-stay student visa. You can work a limited number of hours a year, and Master's graduates may be eligible for a temporary residence permit to look for work or start a business.",
 intake="The main intake is September/October, with a smaller start in January or February for some programmes.",
 hl=dict(tech="French engineering is delivered through the grandes écoles and research universities, with strong aerospace, nuclear, transport and digital sectors.",
         biz="France's business schools rank among the world's most recognised, with strong links to luxury, fashion, finance and international trade.",
         health="French public health teaching, and the large pharmaceutical and research ecosystem, give health and life-science students strong clinical and lab training.",
         arts="France's reputation in fashion, design, architecture, cooking and the arts makes it a draw for creative and culinary students.",
         law="French law, policy and international-relations schools sit close to European institutions, the OECD and UNESCO.",
         sci="France's research organisations such as CNRS and Inserm and its large public science budget give science students a strong research setting."),
 unis=[
  ("Sorbonne University","Paris","https://www.sorbonne-universite.fr","KVXSQ"),
  ("Université Paris-Saclay","Paris region","https://www.universite-paris-saclay.fr","KECSVRX"),
  ("PSL Research University","Paris","https://psl.eu","KSQPFD"),
  ("École Polytechnique","Palaiseau","https://www.polytechnique.edu","ECSK"),
  ("Sciences Po","Paris","https://www.sciencespo.fr","PLFQ"),
  ("HEC Paris","Jouy-en-Josas","https://www.hec.edu","BF"),
  ("ESSEC Business School","Cergy / Paris","https://www.essec.edu","BH"),
  ("INSEAD","Fontainebleau","https://www.insead.edu","B"),
  ("Institut Paul Bocuse","Lyon","https://www.institutpaulbocuse.com","H"),
  ("ISAE-SUPAERO","Toulouse","https://www.isae-supaero.fr","AE"),
  ("École nationale de l'aviation civile (ENAC)","Toulouse","https://www.enac.fr","AT"),
  ("University of Montpellier","Montpellier","https://www.umontpellier.fr","GVX"),
  ("Université Grenoble Alpes","Grenoble","https://www.univ-grenoble-alpes.fr","ECK"),
  ("Université Paris 1 Panthéon-Sorbonne","Paris","https://www.pantheonsorbonne.fr","LFQP"),
  ("Toulouse School of Economics","Toulouse","https://www.tse-fr.eu","F"),
  ("ESMOD","Paris","https://www.esmod.com","oD"),
  ("Institut Français de la Mode (IFM)","Paris","https://www.ifm-paris.com","oD"),
  ("École nationale supérieure des Arts Décoratifs (ENSAD)","Paris","https://www.ensad.fr","D"),
 ])

C["netherlands"] = dict(
 name="the Netherlands", short="the Netherlands",
 degree="Research-university bachelor's degrees take 3 years (4 at universities of applied sciences) and most Master's degrees 1-2 years, with a large number taught in English.",
 cost="Non-EU tuition is typically about €9,000-€20,000 a year (more for some programmes), with living costs of roughly €1,000-€1,500 a month. Housing is tight in the big cities, so apply for it early.",
 visa="Most students come on a residence permit arranged by their university. You can work up to 16 hours a week or full-time in summer, and graduates can apply for a one-year orientation (zoekjaar) permit to look for work.",
 intake="The main intake is September, with a smaller February intake for some programmes. Some deadlines for non-EU applicants fall as early as January-May.",
 hl=dict(tech="Dutch technical universities are strong in engineering, design and high-tech industry, with companies like ASML, Philips and Airbus nearby.",
         biz="The Netherlands is a global trade and logistics hub (Rotterdam, Schiphol, Amsterdam), and many business programmes are taught in English.",
         health="Dutch medical schools and Wageningen, Utrecht and Leiden research make the country strong in health and life science.",
         arts="Dutch design, architecture and the arts have an international reputation, especially in Amsterdam, Rotterdam and Eindhoven.",
         law="The Hague's role in international law, peace and justice gives law and policy students unusual access to institutions.",
         sci="The Netherlands combines high research output with strong agri-food, water and sustainability sectors."),
 unis=[
  ("Delft University of Technology","Delft","https://www.tudelft.nl","EAWCNTM"),
  ("Eindhoven University of Technology","Eindhoven","https://www.tue.nl","ECSI"),
  ("University of Amsterdam","Amsterdam","https://www.uva.nl","QPYFLBSC"),
  ("Utrecht University","Utrecht","https://www.uu.nl","KVXLYPGU"),
  ("Leiden University","Leiden","https://www.universiteitleiden.nl","LPQKX"),
  ("Wageningen University & Research","Wageningen","https://www.wur.nl","GVK"),
  ("Erasmus University Rotterdam","Rotterdam","https://www.eur.nl","BFLXYTM"),
  ("University of Groningen","Groningen","https://www.rug.nl","KXVQB"),
  ("Vrije Universiteit Amsterdam","Amsterdam","https://vu.nl","ZXYV"),
  ("University of Twente","Enschede","https://www.utwente.nl","ECI"),
  ("Maastricht University","Maastricht","https://www.maastrichtuniversity.nl","XYLB"),
  ("Tilburg University","Tilburg","https://www.tilburguniversity.edu","BFLY"),
  ("Hotelschool The Hague","The Hague","https://www.hotelschool.nl","H"),
  ("NHL Stenden University of Applied Sciences","Leeuwarden / The Hague","https://www.nhlstenden.com","HTM"),
  ("Breda University of Applied Sciences","Breda","https://www.buas.nl","HDJ"),
  ("Design Academy Eindhoven","Eindhoven","https://www.designacademy.nl","Do"),
 ])

C["new-zealand"] = dict(
 name="New Zealand", short="New Zealand",
 degree="Bachelor's degrees usually take 3 years (4 with honours) and Master's degrees 1-2 years, with a strong focus on practical, small-class teaching.",
 cost="International tuition is typically about NZ$22,000-NZ$40,000 a year (more for medicine and some professional degrees), plus living costs of roughly NZ$20,000-NZ$27,000 a year, which is also the minimum funds requirement for the visa.",
 visa="You apply for a student visa and can usually work part-time during term. A Post-Study Work visa is available after eligible qualifications, with a longer stay for higher-level degrees; check Immigration New Zealand for current conditions.",
 intake="The two main intakes are February and July.",
 hl=dict(tech="New Zealand engineering and computing schools emphasise practical project work, with growing sectors in software, agritech, aerospace and renewable energy.",
         biz="Business and tourism programmes benefit from New Zealand's export, agribusiness and tourism industries, and small class sizes give direct access to staff.",
         health="Otago and Auckland have long-established health programmes, and the country's public-health and sport sectors support applied learning.",
         arts="New Zealand's film, design and Māori and Pacific arts make creative and humanities study distinctive.",
         law="New Zealand's law and education programmes are English-medium and recognised in other common-law countries.",
         sci="Marine, agricultural, geological and environmental research is a particular strength of New Zealand's universities."),
 unis=[
  ("University of Auckland","Auckland","https://www.auckland.ac.nz","ECKVXBLWD"),
  ("University of Otago","Dunedin","https://www.otago.ac.nz","XVKZRY"),
  ("Victoria University of Wellington","Wellington","https://www.wgtn.ac.nz","LPQWD"),
  ("University of Canterbury","Christchurch","https://www.canterbury.ac.nz","EGKU"),
  ("Massey University","Palmerston North / Auckland","https://www.massey.ac.nz","GAVZD"),
  ("University of Waikato","Hamilton","https://www.waikato.ac.nz","CBL"),
  ("Lincoln University","Lincoln","https://www.lincoln.ac.nz","GBH"),
  ("Auckland University of Technology (AUT)","Auckland","https://www.aut.ac.nz","DJHBCZ"),
 ])

C["united-arab-emirates"] = dict(
 name="the United Arab Emirates", short="the UAE",
 degree="Degrees follow international formats (3-4 year bachelor's, 1-2 year master's), and many campuses are branches of UK, US, Indian or Australian universities.",
 cost="Tuition varies widely: roughly AED 40,000-AED 120,000 or more a year at private and branch campuses, plus accommodation and living costs that depend heavily on the emirate. The UAE has no personal income tax.",
 visa="Students are sponsored by their university for a student residence visa. There is no single post-study work visa, but graduates can be sponsored by employers, and long-term Golden Visa options exist for exceptional students and professionals (check the official UAE portals).",
 intake="Most universities start in September, with another main intake in January or February and a few in May.",
 hl=dict(tech="The UAE is investing heavily in aerospace, AI, energy and smart-city technology, and universities such as Khalifa and MBZUAI focus on those fields.",
         biz="Dubai and Abu Dhabi are regional hubs for finance, trade, aviation and tourism, giving business and hospitality students direct local career routes.",
         health="The UAE's growing healthcare sector and newer medical schools support clinical placements, though international options are fewer than in older systems.",
         arts="Design, media and architecture programmes sit within the country's fast-growing creative and cultural scene.",
         law="Law and policy students can study the UAE's mix of civil and common-law traditions and its role as a regional government and trade centre.",
         sci="Research funding in energy, materials and the environment supports science study at the leading UAE universities."),
 unis=[
  ("Khalifa University","Abu Dhabi","https://www.ku.ac.ae","EANCK"),
  ("NYU Abu Dhabi","Abu Dhabi","https://nyuad.nyu.edu","KCSQE"),
  ("Mohamed bin Zayed University of Artificial Intelligence (MBZUAI)","Abu Dhabi","https://mbzuai.ac.ae","CSI"),
  ("United Arab Emirates University","Al Ain","https://www.uaeu.ac.ae","EBXGL"),
  ("American University of Sharjah","Sharjah","https://www.aus.edu","EWDB"),
  ("University of Sharjah","Sharjah","https://www.sharjah.ac.ae","XRE"),
  ("Heriot-Watt University Dubai","Dubai","https://www.hw.ac.uk/dubai","EBW"),
  ("University of Birmingham Dubai","Dubai","https://www.birmingham.ac.ae","B"),
  ("Middlesex University Dubai","Dubai","https://www.mdx.ac.ae","BDC"),
  ("Zayed University","Abu Dhabi / Dubai","https://www.zu.ac.ae","DBJ"),
  ("Emirates Aviation University","Dubai","https://www.eau.ac.ae","AT"),
  ("Mohammed Bin Rashid University of Medicine and Health Sciences","Dubai","https://www.mbru.ac.ae","X"),
  ("Emirates Academy of Hospitality Management","Dubai","https://www.emiratesacademy.edu","H"),
  ("BITS Pilani Dubai Campus","Dubai","https://www.bits-pilani.ac.in/dubai","EC"),
 ])

C["singapore"] = dict(
 name="Singapore", short="Singapore",
 degree="Bachelor's degrees take 3-4 years and Master's degrees 1-2 years, taught in English and often with internships built in.",
 cost="Tuition for international students is typically about S$17,500-S$40,000 or more a year (less with a Tuition Grant, which comes with a three-year work commitment in Singapore), plus living costs of roughly S$12,000-S$20,000 a year.",
 visa="You apply for a Student's Pass through the university. Full-time university students can usually work a limited number of hours a week in term, and graduates can look for work under the Employment Pass or other work passes, which depend on salary and skills criteria.",
 intake="The main intake is August, with a smaller January start for selected programmes and polytechnics.",
 hl=dict(tech="Singapore's engineering and computing schools sit close to a dense tech, semiconductor, aviation and maritime sector in a very small country.",
         biz="Singapore is one of Asia's main finance, trade and shipping centres, and business schools place students in the region's regional offices.",
         health="Singapore's well-funded public hospitals, Duke-NUS and its biomedical research sector support health and life-science learning.",
         arts="Creative programmes take advantage of Singapore's art institutions, design industry and links across Asia.",
         law="Singapore's legal and public-administration systems are respected globally, and its public-policy school draws regional civil servants.",
         sci="Heavy state investment in research and biomedical science supports science study at NUS and NTU."),
 unis=[
  ("National University of Singapore (NUS)","Singapore","https://www.nus.edu.sg","ECSKXVLBFQW"),
  ("Nanyang Technological University (NTU)","Singapore","https://www.ntu.edu.sg","EACSKBDJ"),
  ("Singapore Management University (SMU)","Singapore","https://www.smu.edu.sg","BFLCY"),
  ("Singapore University of Technology and Design (SUTD)","Singapore","https://www.sutd.edu.sg","EWDC"),
  ("Singapore Institute of Technology (SIT)","Singapore","https://www.singaporetech.edu.sg","EHC"),
  ("Singapore University of Social Sciences (SUSS)","Singapore","https://www.suss.edu.sg","YUB"),
  ("LASALLE College of the Arts","Singapore","https://www.lasalle.edu.sg","DQ"),
  ("Nanyang Academy of Fine Arts (NAFA)","Singapore","https://www.nafa.edu.sg","Do"),
  ("Duke-NUS Medical School","Singapore","https://www.duke-nus.edu.sg","X"),
  ("Lee Kuan Yew School of Public Policy","Singapore","https://lkyspp.nus.edu.sg","P"),
  ("Singapore Polytechnic (Singapore Maritime Academy)","Singapore","https://www.sp.edu.sg","MT"),
  ("At-Sunrice GlobalChef Academy","Singapore","https://www.at-sunrice.com","H"),
 ])


def q(s):
    return "'" + s.replace("'", "''") + "'"


def rid(*parts):
    return str(uuid.uuid5(NS, "|".join(parts)))


def unis_for(country, tags):
    scored = []
    for i, (name, city, url, t) in enumerate(country["unis"]):
        score = sum(1 for c in tags if c in t)
        if score:
            scored.append((-score, i, name, city, url))
    scored.sort()
    return [(n, c, u) for _, _, n, c, u in scored[:4]]


def write(countries, path, label):
  rows = []
  for cslug, c in countries.items():
      cname = c["name"]
      for sslug, (sname, tags, grp) in SUBJ.items():
          # about
          about = (
              f"<p>{html.escape(sname)} in {html.escape(cname)}: {html.escape(c['hl'][grp])}</p>"
              f"<p>{html.escape(c['degree'])}</p>"
              f"<p>{html.escape(c['cost'])}</p>"
              f"<p>{html.escape(c['visa'])}</p>"
              f"<p><em>Fees, visa rules and policies change, so confirm current figures with the university and the official government source before you apply.</em></p>"
          )
          why = (
              "<ul>"
              f"<li>{html.escape(c['hl'][grp])}</li>"
              f"<li>{html.escape(c['intake'])}</li>"
              f"<li>{html.escape(c['degree'])}</li>"
              f"<li>After you graduate: {html.escape(c['visa'])}</li>"
              "</ul>"
          )
          rows.append((cslug, sslug, "about", f"About {sname} in {cname}", None, about, None, 0))
          rows.append((cslug, sslug, "why", f"Why study {sname} in {cname}", None, why, None, 0))
          for i, (n, city, url) in enumerate(unis_for(c, tags)):
              rows.append((cslug, sslug, "university", n, city, None, url, i))

  out = [f"-- Country-specific content for the 30 subject pages: {label} (generated by gen_country_subjects.py).",
         "-- Rows have country_id set and no specialization / study level: they replace the generic about / why /",
         "-- university blocks on /study-abroad/<country>/<subject> and /subjects/<subject>?from=<country>.",
         "-- Safe to re-run: ids are deterministic and the insert upserts.",
         "BEGIN;"]
  for cslug, sslug, sec, title, sub, body, url, order in rows:
      i = rid(cslug, sslug, sec, title)
      out.append(
          "INSERT INTO subject_sections (id, subject_id, country_id, section, title, subtitle, body, url, status, display_order) "
          f"SELECT '{i}', s.id, c.id, '{sec}', {q(title)}, {q(sub) if sub else 'NULL'}, {q(body) if body else 'NULL'}, {q(url) if url else 'NULL'}, 'published', {order} "
          f"FROM subjects s, countries c WHERE s.slug = '{sslug}' AND c.slug = '{cslug}' "
          "ON CONFLICT (id) DO UPDATE SET title = EXCLUDED.title, subtitle = EXCLUDED.subtitle, body = EXCLUDED.body, url = EXCLUDED.url, status = 'published', display_order = EXCLUDED.display_order;"
      )
  out.append("COMMIT;")
  open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
  print(len(rows), "rows")


if __name__ == "__main__":
  write(C, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sql", "seed_subject_content_by_country.sql"), "batch 1")
