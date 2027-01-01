import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_country_subjects import write

C = {}

def mk(slug, name, short, degree, cost, visa, intake, tech, biz, health, arts, law, sci, unis):
    C[slug] = dict(name=name, short=short, degree=degree, cost=cost, visa=visa, intake=intake,
                   hl=dict(tech=tech, biz=biz, health=health, arts=arts, law=law, sci=sci), unis=unis)

VISA = "Students apply for a student visa or study permit supported by the university. Work rights are limited, so check the current rules."
FR_DEG = "Bachelor's degrees usually take 3-4 years and Master's degrees 2 years, taught mainly in French."
EN_DEG = "Bachelor's degrees usually take 3-4 years and Master's degrees 1-2 years, taught in English."
LOWCOST = "Public university fees are low, and living costs are roughly US$250-$600 a month."

mk("burkina-faso", "Burkina Faso", "Burkina Faso", FR_DEG, LOWCOST, VISA,
 "The main intake is October. Check current travel advice before planning to study here.",
 "Engineering and IT programmes in Ouagadougou serve infrastructure, energy and mining sectors.",
 "Business programmes link to agriculture, mining and regional trade.",
 "Medical and public-health programmes address tropical disease and rural health.",
 "Ouagadougou hosts FESPACO, Africa's major film festival, supporting film and media study.",
 "Law and policy programmes engage with francophone West African systems.",
 "Agriculture and Sahel ecology support agronomy and environmental science.",
 [("Joseph Ki-Zerbo University","Ouagadougou","https://www.ujkz.bf","EXKLBQVYUSP"),
  ("Nazi Boni University","Bobo-Dioulasso","https://www.univ-bobo.bf","EKGVBLYU"),
  ("2iE International Institute for Water and Environmental Engineering","Ouagadougou","https://www.2ie-edu.org","ECGV"),
  ("Université Saint Thomas d'Aquin","Ouagadougou","https://www.usta.bf","BLUC"),
  ("Institut Supérieur des Sciences de la Santé","Bobo-Dioulasso","https://www.univ-bobo.bf","XR")])

mk("mali", "Mali", "Mali", FR_DEG, LOWCOST, VISA,
 "The main intake is October. Check current travel advice before planning to study here.",
 "Engineering and IT programmes serve mining, energy and infrastructure sectors.",
 "Business programmes link to agriculture, gold mining and regional trade.",
 "Medical and public-health programmes address tropical disease and community health.",
 "Timbuktu and Djenné's heritage and Mali's music tradition support cultural study.",
 "Law and policy programmes engage with Sahel governance and francophone systems.",
 "Agriculture and Niger-river ecology support agronomy and environmental science.",
 [("University of Bamako (USTTB / USJPB / USSGB)","Bamako","https://www.usttb.edu.ml","EXKLBQVYUSP"),
  ("Institut Polytechnique Rural de Katibougou","Koulikoro","https://www.iprikati.edu.ml","GVE"),
  ("Université Catholique de l'Afrique de l'Ouest (Mali)","Bamako","https://www.ucao.org","BLUC"),
  ("Faculté de Médecine et d'Odontostomatologie","Bamako","https://www.fmpos.ml","XR"),
  ("Institut Universitaire de Gestion","Bamako","https://www.iug.edu.ml","BC")])

mk("niger", "Niger", "Niger", FR_DEG, LOWCOST, VISA,
 "The main intake is October. Check current travel advice before planning to study here.",
 "Engineering and IT programmes serve mining, energy and infrastructure sectors.",
 "Business programmes link to uranium, agriculture and regional trade.",
 "Medical and public-health programmes address tropical disease and nutrition.",
 "Niger's nomadic and Hausa cultures support anthropology and cultural study.",
 "Law and policy programmes engage with Sahel governance and francophone systems.",
 "Sahel ecology, desertification and agriculture make Niger relevant for environmental study.",
 [("Abdou Moumouni University","Niamey","https://www.uam.edu.ne","EXKLBQVYUSPG"),
  ("Université Islamique du Niger","Say","https://www.uinniger.org","LBYU"),
  ("Université de Maradi","Maradi","https://www.univ-maradi.net","GVKBY"),
  ("Université de Zinder","Zinder","https://www.univ-zinder.org","KBYU"),
  ("Institut Supérieur de Gestion","Niamey","https://www.isgniger.org","BC")])

mk("sierra-leone", "Sierra Leone", "Sierra Leone", EN_DEG,
 "International tuition is typically about US$1,500-$4,000 a year, and living costs are roughly US$300-$600 a month.", VISA,
 "The main intake is September/October.",
 "Engineering and IT programmes serve mining, infrastructure and energy sectors.",
 "Business programmes link to mining, agriculture and regional trade.",
 "Medical and public-health programmes draw on lessons from outbreak response and community health.",
 "Freetown's history and music support heritage and creative study.",
 "Law and policy programmes engage with post-conflict governance and justice.",
 "Agriculture, mining science and tropical ecology support life and earth science.",
 [("University of Sierra Leone (Fourah Bay College)","Freetown","https://www.fbc.edu.sl","EKBLQVYUSP"),
  ("Njala University","Njala","https://www.njala.edu.sl","GVKBU"),
  ("Milton Margai College of Education and Technology","Freetown","https://www.mmcet.edu.sl","UYE"),
  ("College of Medicine and Allied Health Sciences","Freetown","https://www.comahs.edu.sl","XR"),
  ("Ernest Bai Koroma University of Science and Technology","Makeni","https://www.ebkustsl.edu.sl","ECKBGV")])

mk("liberia", "Liberia", "Liberia", EN_DEG,
 "International tuition is typically about US$1,500-$4,000 a year, and living costs are roughly US$300-$600 a month.", VISA,
 "The main intake is September.",
 "Engineering and IT programmes serve infrastructure, mining and energy sectors.",
 "Business programmes link to mining, agriculture and the maritime registry.",
 "Medical and public-health programmes draw on lessons from outbreak response and community health.",
 "Monrovia's history and music support heritage and creative study.",
 "Law and policy programmes engage with post-conflict governance and justice.",
 "Rainforest and agriculture support ecology and environmental science.",
 [("University of Liberia","Monrovia","https://www.ul.edu.lr","EXKLBQVYUSP"),
  ("Cuttington University","Suakoko","https://www.cuttington.edu.lr","BKLUYG"),
  ("A.M. Dogliotti College of Medicine","Monrovia","https://www.ul.edu.lr","X"),
  ("United Methodist University","Monrovia","https://www.umu.edu.lr","BLUYE"),
  ("Stella Maris Polytechnic","Monrovia","https://www.smp.edu.lr","BEC")])

mk("gambia", "the Gambia", "Gambia", EN_DEG,
 "International tuition is typically about US$1,500-$4,000 a year, and living costs are roughly US$300-$600 a month.", VISA,
 "The main intake is September/October.",
 "Engineering and IT programmes serve infrastructure and the digital economy.",
 "Business programmes link to tourism, agriculture and regional trade.",
 "Medical and public-health programmes address tropical disease and community health.",
 "Gambian music and storytelling traditions support cultural and creative study.",
 "Law and policy programmes engage with West African and Commonwealth systems.",
 "River Gambia and coastal ecosystems support environmental and life science.",
 [("University of The Gambia","Serrekunda","https://www.utg.edu.gm"," EXKLBQVYUSPG".strip()),
  ("American International University West Africa","Kanifing","https://www.aiuwa.edu.gm","BCLE"),
  ("Gambia College","Brikama","https://www.gambiacollege.edu.gm","UXY"),
  ("Management Development Institute","Kanifing","https://www.mdi.gm","BC"),
  ("Gambia Technical Training Institute","Kanifing","https://www.gtti.edu.gm","EC")])

mk("guinea", "Guinea", "Guinea", FR_DEG, LOWCOST, VISA,
 "The main intake is October.",
 "Engineering and IT programmes serve mining, hydropower and infrastructure sectors.",
 "Business programmes link to bauxite mining, agriculture and regional trade.",
 "Medical and public-health programmes address tropical disease and community health.",
 "Guinea's music and dance heritage support cultural and creative study.",
 "Law and policy programmes engage with francophone West African systems.",
 "Mining science and agriculture draw on Guinea's rich natural resources.",
 [("Gamal Abdel Nasser University of Conakry","Conakry","https://www.uganc.edu.gn","EXKLBQVYUSP"),
  ("Université Général Lansana Conté de Sonfonia","Conakry","https://www.ugls.edu.gn","EXKLBY"),
  ("Université de Kankan","Kankan","https://www.univ-kankan.edu.gn","GVKBYU"),
  ("Institut Supérieur des Mines et Géologie de Boké","Boké","https://www.ismgb.edu.gn","EKN"),
  ("Université Kofi Annan de Guinée","Conakry","https://www.ukag.edu.gn","BCLY")])

mk("gabon", "Gabon", "Gabon", FR_DEG,
 "Public university fees are low, and living costs in Libreville are roughly US$600-$1,000 a month.", VISA,
 "The main intake is October.",
 "Engineering and IT programmes serve the oil, mining and forestry sectors.",
 "Libreville's energy-based economy supports business and finance study.",
 "Medical and public-health programmes address tropical disease and regional health.",
 "Gabon's cultural heritage and forest-based traditions support arts and heritage study.",
 "Law and policy programmes engage with Central African governance.",
 "Rainforest and national parks make Gabon a notable setting for conservation and ecology study.",
 [("Omar Bongo University","Libreville","https://www.uob.ga","EXKLBQVYUSP"),
  ("University of Science and Technology of Masuku","Franceville","https://www.ustm.ga","EKSGVX"),
  ("Université des Sciences de la Santé","Libreville","https://www.uss.ga","XR"),
  ("Institut Africain d'Informatique (Gabon)","Libreville","https://www.iai-gabon.org","C"),
  ("École Nationale des Eaux et Forêts","Libreville","https://www.enef.ga","GV")])

mk("lesotho", "Lesotho", "Lesotho", EN_DEG,
 "International tuition is typically about US$2,000-$5,000 a year, and living costs are roughly US$300-$600 a month.", VISA,
 "The main intake is August/September.",
 "Engineering and IT programmes serve infrastructure, water and energy sectors.",
 "Business programmes link to textiles, water exports and regional trade.",
 "Medical and public-health programmes address HIV and community health.",
 "Basotho culture and mountain heritage support arts and tourism study.",
 "Law and policy programmes engage with Southern African governance.",
 "Mountain environments and water resources support environmental science.",
 [("National University of Lesotho","Roma","https://www.nul.ls","EXKLBQVYUSPG"),
  ("Limkokwing University of Creative Technology Lesotho","Maseru","https://www.limkokwing.net/lesotho","DJBC"),
  ("Lesotho College of Education","Maseru","https://www.lce.ac.ls","UY"),
  ("Botho University Lesotho","Maseru","https://www.bothouniversity.com","BCHE"),
  ("Lesotho Agricultural College","Maseru","https://www.lac.ac.ls","GV")])

mk("eswatini", "Eswatini", "Eswatini", EN_DEG,
 "International tuition is typically about US$2,000-$5,000 a year, and living costs are roughly US$300-$600 a month.", VISA,
 "The main intake is August/September.",
 "Engineering and IT programmes serve manufacturing, sugar and agro-processing sectors.",
 "Business programmes link to sugar, manufacturing and regional trade.",
 "Medical and public-health programmes address HIV and community health.",
 "Swazi royal culture and craft traditions support arts and heritage study.",
 "Law and policy programmes engage with Southern African governance.",
 "Wildlife reserves and agriculture support ecology and agricultural science.",
 [("University of Eswatini","Kwaluseni","https://www.uniswa.sz","EXKLBQVYUSPG"),
  ("Southern Africa Nazarene University","Manzini","https://www.sanu.ac.sz","BUYX"),
  ("Limkokwing University of Creative Technology Eswatini","Mbabane","https://www.limkokwing.net/eswatini","DJBC"),
  ("Eswatini Medical Christian University","Mbabane","https://www.emcu.ac.sz","X"),
  ("Royal Science and Technology Park","Mbabane","https://www.rstp.org.sz","EC")])

write(C, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sql", "seed_subject_content_by_country_batch11.sql"), "batch 11")
