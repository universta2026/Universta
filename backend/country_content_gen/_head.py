import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_country_subjects import write

C = {}

def mk(slug, name, short, degree, cost, visa, intake, tech, biz, health, arts, law, sci, unis):
    C[slug] = dict(name=name, short=short, degree=degree, cost=cost, visa=visa, intake=intake,
                   hl=dict(tech=tech, biz=biz, health=health, arts=arts, law=law, sci=sci), unis=unis)

VISA = "Students apply for a student visa or study permit supported by the university. Work rights are limited, so check the current rules."
ADV = "Students apply for a student visa. Security and travel conditions can change quickly, so check official travel advice and confirm current arrangements with the university before applying."
EN = "Bachelor's degrees usually take 3-4 years and Master's degrees 1-2 years, taught in English."
FR = "Bachelor's degrees usually take 3-4 years and Master's degrees 2 years, taught mainly in French."
PT = "Bachelor's degrees usually take 3-4 years and Master's degrees 2 years, taught mainly in Portuguese."
AR = "Bachelor's degrees usually take 4 years (5-6 for medicine and engineering) and Master's degrees 2 years, taught mainly in Arabic."
LOW = "Public university fees are low, and living costs are roughly US$250-$600 a month. Confirm current fees with the university."
ISL = "Tuition is typically about US$3,000-$9,000 a year, and living costs are roughly US$700-$1,300 a month. Confirm current fees with the institution."
PAC = "Tuition is typically about US$2,500-$7,000 a year, and living costs are roughly US$600-$1,200 a month. Confirm current fees with the institution."
