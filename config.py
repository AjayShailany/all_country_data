
import os
db_config = {
    "host": "localhost",
    "user": "root",
    "password": "ajay@123",
    "database": "all_country"
}
# ========= DOWNLOAD CONFIG =========
DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# ========= COUNTRY CONFIG =========
COUNTRIES = [
    {
        "country": "South Africa",
        "agency_id": "SAHPRA",
        "docket_id": "SAHPRA",
        "url": "https://www.sahpra.org.za/medical-devices-and-in-vitro-diagnostics-guidelines/",
        "document_type": "guideline",
    },
    {
        "country": "Nigeria",
        "agency_id": "NAFDAC",
        "docket_id": "NAFDAC",
        "url": "https://nafdac.gov.ng/vaccines-biologicals/vaccines-biologicals-guidelines/",
        "document_type": "guideline",
    },
   {
        "country": "SAUDI",
        "url": "https://www.sfda.gov.sa/en/Guide?keys=&date%5Bmin%5D=&date%5Bmax%5D=&tags=3",
        "docket_id": "SFDA",
        "document_type": "Guideline",
        "agency_id": "SFDA",
        "pages": 4  
    },
    {
        "country": "SINGAPORE",
        "url": "https://www.hsa.gov.sg/medical-devices/guidance-documents",
        "docket_id": "HSA",
        "document_type": "Guideline",
        "agency_id": "HSA",
        "pages": 1  
    },
     {
    "country": "korea",
    "url": "https://www.mfds.go.kr/eng/brd/m_40/list.do?srchFr=&srchTo=&srchWord=&srchTp=&itm_seq_1=0&itm_seq_2=0&multi_itm_seq=0&company_cd=&company_nm=",
    "docket_id": "MFDS",
    "document_type": "Guideline",
    "agency_id": "MFDS",
    "pages": 4  
},
    {
    "country": "Canada",
    "url": "https://www.canada.ca/en/health-canada/services/drugs-health-products/medical-devices/application-information/guidance-documents.html",
    "docket_id": "HEAILTH-CANADA",
    "document_type": "Guideline",
    "agency_id": "HEAITH-CANADA",
    "pages": 4  
    },
    
    {
    "country": "India",
    "url": "https://cdsco.gov.in/opencms/opencms/en/Medical-Device-Diagnostics/Medical-Device-Diagnostics/#",
    "docket_id": "CDSCO",
    "document_type": "Guideline",
    "agency_id": "CDSCO"
   },
    {
    "country": "Ireland",
    "url": "https://www.hpra.ie/regulation/medical-devices/documents-and-guidance/guidance-documents",
    "docket_id": "HPRA",
    "document_type": "Guideline",
    "agency_id": "HPRA",
    "pages": 1
},
    {
    "country": "Belgium",
    "url": "https://www.afmps.be/fr/usage_humain/produits_de_sante/dispositifs_medicaux_et_leurs_accessoires/etablissements_et_5",
    "docket_id": "AFMPS",
    "document_type": "Guideline",
    "agency_id": "AFMPS",
    "pages": 1
}

  ]


