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
PT_DEG = "Bachelor's degrees usually take 3-4 years and Master's degrees 2 years, taught mainly in Portuguese."

mk("senegal", "Senegal", "Senegal", FR_DEG,
 "Public university fees are low for international students, and living costs are roughly US$400-$800 a month.", VISA,
 "The main intake is October.",
 "Engineering and IT programmes in Dakar serve a growing technology and infrastructure sector.",
 "Dakar is a West African business and trade hub with strong regional links.",
 "Medical and public-health programmes address tropical disease and regional health.",
 "Dakar's music, art and the Biennale make it a centre for West African creative study.",
 "Law and policy programmes engage with francophone African legal systems and regional integration.",
 "Marine, fisheries and agricultural science draw on Senegal's coast and river systems.",
 [("Cheikh Anta Diop University","Dakar","https://www.ucad.sn","EXKLBQVYUSP"),
  ("Gaston Berger University","Saint-Louis","https://www.ugb.sn","EKLBCYU"),
  ("Université Amadou Hampâté Bâ","Dakar","https://www.uahb.sn","BLUY"),
  ("Dakar Bourguiba University","Dakar","https://www.udb.sn","BCEH"),
  ("Institut Supérieur de Management (ISM)","Dakar","https://www.ism.edu.sn","BCJ")])

mk("cote-divoire", "Côte d'Ivoire", "Côte d'Ivoire", FR_DEG,
 "Public university fees are low, and private institutions typically charge about US$1,500-$5,000 a year. Living costs are roughly US$400-$800 a month.", VISA,
 "The main intake is October.",
 "Engineering and IT programmes at Yamoussoukro and Abidjan serve a growing infrastructure and tech sector.",
 "Abidjan is a major West African financial and trade centre.",
 "Medical and public-health programmes address regional health priorities.",
 "Abidjan's music, fashion and media scene supports creative study.",
 "Law and policy programmes engage with francophone and West African systems.",
 "Agriculture, particularly cocoa and tropical crops, supports agronomy and food science.",
 [("Félix Houphouët-Boigny University","Abidjan","https://www.univ-fhb.edu.ci","EXKLBQVYUSP"),
  ("Institut National Polytechnique Houphouët-Boigny","Yamoussoukro","https://www.inphb.edu.ci","ECGKB"),
  ("Université Alassane Ouattara","Bouaké","https://www.uao.edu.ci","KBLYU"),
  ("Université Nangui Abrogoua","Abidjan","https://www.una.ci","KGVB"),
  ("Université Jean Lorougnon Guédé","Daloa","https://www.ujlog.edu.ci","GVKB")])

mk("cameroon", "Cameroon", "Cameroon",
 "Bachelor's degrees usually take 3-4 years and Master's degrees 2 years, taught in French and English.",
 "Public university fees are low, and living costs are roughly US$300-$700 a month.", VISA,
 "The main intake is October.",
 "Engineering and IT programmes serve infrastructure, energy and agriculture sectors.",
 "Cameroon is the economic hub of Central Africa, supporting business and trade study.",
 "Medical and public-health programmes address tropical disease and rural health.",
 "A bilingual culture and a lively music scene support media and creative study.",
 "Cameroon's dual common-law and civil-law system makes it distinctive for law study.",
 "Rainforest, Mount Cameroon and Lake Chad support ecology and environmental science.",
 [("University of Yaoundé I","Yaoundé","https://www.uy1.uninet.cm","EXKLBQVYUSP"),
  ("University of Buea","Buea","https://www.ubuea.cm","EXKLBYUGV"),
  ("University of Douala","Douala","https://www.univ-douala.com","EBKLYUC"),
  ("Catholic University of Central Africa","Yaoundé","https://www.ucac-icy.net","BLYUC"),
  ("University of Dschang","Dschang","https://www.univ-dschang.org","GVKBE")])

mk("mozambique", "Mozambique", "Mozambique", PT_DEG,
 "Public university fees are low, and living costs are roughly US$350-$700 a month.", VISA,
 "The main intake is February/March.",
 "Engineering programmes serve energy, gas, ports and infrastructure sectors.",
 "Maputo's growing energy and logistics economy supports business and trade study.",
 "Medical and public-health programmes address HIV, malaria and community health.",
 "Maputo's architecture and music reflect Portuguese and African heritage.",
 "Law and policy programmes engage with Lusophone and Southern African systems.",
 "Coastal and marine ecosystems support marine biology and environmental science.",
 [("Eduardo Mondlane University","Maputo","https://www.uem.mz","EXKLBQVYUSPG"),
  ("Pedagogical University","Maputo","https://www.up.ac.mz","UYB"),
  ("Catholic University of Mozambique","Beira","https://www.ucm.ac.mz","BLXUYC"),
  ("Higher Institute of Science and Technology of Mozambique","Maputo","https://www.isctem.ac.mz","ECB"),
  ("Lúrio University","Nampula","https://www.unilurio.ac.mz","XBGVK")])

mk("madagascar", "Madagascar", "Madagascar", FR_DEG,
 "Public university fees are low, and living costs are roughly US$250-$500 a month.", VISA,
 "The main intake is October/November.",
 "Engineering and IT programmes serve infrastructure, mining and energy sectors.",
 "Business programmes link to agriculture, mining and tourism.",
 "Medical and public-health programmes address tropical disease and community health.",
 "Malagasy culture and heritage support arts and tourism study.",
 "Law and policy programmes engage with development and conservation governance.",
 "Madagascar's unique biodiversity makes it a world-leading place for ecology and conservation study.",
 [("University of Antananarivo","Antananarivo","https://www.univ-antananarivo.mg","EXKLBQVYUSPG"),
  ("University of Toamasina","Toamasina","https://www.univ-toamasina.mg","BKLYU"),
  ("University of Mahajanga","Mahajanga","https://www.univ-mahajanga.mg","XBKYG"),
  ("University of Fianarantsoa","Fianarantsoa","https://www.univ-fianarantsoa.mg","BEKYU"),
  ("Institut Supérieur de Technologie d'Antananarivo","Antananarivo","https://www.iss.mg","EC")])

mk("malawi", "Malawi", "Malawi", EN_DEG,
 "International tuition is typically about US$1,500-$4,000 a year, and living costs are roughly US$300-$600 a month.", VISA,
 "The main intake is September.",
 "Engineering and IT programmes serve infrastructure, energy and agriculture-linked industries.",
 "Business programmes link to agribusiness and regional trade.",
 "Medical and public-health programmes address HIV, malaria and nutrition.",
 "Lake Malawi's culture and tourism support arts and hospitality study.",
 "Law and policy programmes engage with development and Southern African governance.",
 "Agriculture, fisheries and Lake Malawi's biodiversity support life and environmental science.",
 [("University of Malawi","Zomba","https://www.unima.ac.mw","EXKLBQVYUSP"),
  ("Malawi University of Science and Technology","Thyolo","https://www.must.ac.mw","ECKS"),
  ("Lilongwe University of Agriculture and Natural Resources","Lilongwe","https://www.luanar.ac.mw","GVKB"),
  ("Mzuzu University","Mzuzu","https://www.mzuni.ac.mw","BKYUGX"),
  ("Kamuzu University of Health Sciences","Blantyre","https://www.kuhes.ac.mw","XR")])

mk("namibia", "Namibia", "Namibia", EN_DEG,
 "International tuition is typically about US$3,000-$7,000 a year, and living costs are roughly US$400-$800 a month.", VISA,
 "The main intake is February.",
 "Engineering and IT programmes serve mining, renewable energy and infrastructure sectors.",
 "Business programmes link to mining, fishing, tourism and regional trade.",
 "Medical and public-health programmes address regional health priorities.",
 "Namibia's landscapes and tourism sector support hospitality and creative study.",
 "Law and policy programmes engage with Southern African governance.",
 "The Namib desert and Atlantic coast support geology, ecology and renewable-energy research.",
 [("University of Namibia","Windhoek","https://www.unam.edu.na","EXKLBQVYUSP"),
  ("Namibia University of Science and Technology","Windhoek","https://www.nust.na","ECBDHW"),
  ("International University of Management","Windhoek","https://www.ium.edu.na","BCLH"),
  ("Welwitchia University","Walvis Bay","https://www.welwitchia.edu.na","BC"),
  ("Triumphant College","Windhoek","https://www.triumphant.edu.na","BC")])

mk("angola", "Angola", "Angola", PT_DEG,
 "Tuition at private universities is typically about US$2,000-$6,000 a year, and living costs are high in Luanda.", VISA,
 "The main intake is February/March.",
 "Engineering programmes serve the oil, gas and construction sectors.",
 "Luanda's energy-based economy supports business and finance study.",
 "Medical and public-health programmes address regional health priorities.",
 "Luanda's music and architecture reflect Portuguese and African heritage.",
 "Law and policy programmes engage with Lusophone and Southern African systems.",
 "Geology and petroleum science draw on Angola's resource-rich setting.",
 [("Agostinho Neto University","Luanda","https://www.uan.ao","EXKLBQVYUSP"),
  ("Catholic University of Angola","Luanda","https://www.ucan.edu","BLXEUYC"),
  ("Metodista University of Angola","Luanda","https://www.uma.ao","BLUYX"),
  ("Jean Piaget University of Angola","Luanda","https://www.unipiaget.ao","BXLC"),
  ("Katyavala Bwila University","Benguela","https://www.ukb.ao","UXBY")])

mk("benin", "Benin", "Benin", FR_DEG,
 "Public university fees are low, and living costs are roughly US$300-$600 a month.", VISA,
 "The main intake is October.",
 "Engineering and IT programmes serve infrastructure, energy and port-related sectors.",
 "Cotonou's port and trade role supports business and logistics study.",
 "Medical and public-health programmes address regional health priorities.",
 "Benin's heritage, from Abomey to Ouidah, supports arts and cultural study.",
 "Law and policy programmes engage with francophone West African systems.",
 "Agriculture, particularly cotton, supports agronomy and food science.",
 [("University of Abomey-Calavi","Abomey-Calavi","https://www.uac.bj","EXKLBQVYUSPG"),
  ("University of Parakou","Parakou","https://www.univ-parakou.bj","XLBGVYU"),
  ("Institut Universitaire du Bénin","Cotonou","https://www.iub.bj","BC"),
  ("École Polytechnique d'Abomey-Calavi","Abomey-Calavi","https://www.epac.uac.bj","EC"),
  ("Université Nationale des Sciences, Technologies, Ingénierie et Mathématiques","Abomey","https://www.unstim.bj","ECKS")])

mk("togo", "Togo", "Togo", FR_DEG,
 "Public university fees are low, and living costs are roughly US$300-$600 a month.", VISA,
 "The main intake is October.",
 "Engineering and IT programmes serve infrastructure and port-related sectors.",
 "Lomé's port and trade role supports business and logistics study.",
 "Medical and public-health programmes address regional health priorities.",
 "Lomé's markets, music and art support creative study.",
 "Law and policy programmes engage with francophone West African systems.",
 "Agriculture and environmental programmes draw on Togo's tropical landscapes.",
 [("University of Lomé","Lomé","https://www.univ-lome.tg","EXKLBQVYUSPG"),
  ("University of Kara","Kara","https://www.univ-kara.net","KBLYUEGV"),
  ("Université Catholique de l'Afrique de l'Ouest (Togo)","Lomé","https://www.ucao.org","BLUYC"),
  ("Institut Africain d'Informatique","Lomé","https://www.iai-togo.tg","C"),
  ("Ecole Supérieure des Techniques Biologiques et Alimentaires","Lomé","https://www.univ-lome.tg","GVK")])

write(C, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sql", "seed_subject_content_by_country_batch10.sql"), "batch 10")
