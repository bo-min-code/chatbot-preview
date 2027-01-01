import glob
import win32com.client
import os
import logging

# python -m venv venv
# ./venv/Scripts/activate.ps1
# python.exe -m pip install --upgrade pip
# pip install pywin32

# 로그 생성
log = logging.getLogger()

# 로그의 레벨
log.setLevel(logging.INFO)
# log 출력 형식
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
# log를 파일에 출력
file_handler = logging.FileHandler("01_pdf2word.log")
file_handler.setFormatter(formatter)
log.addHandler(file_handler)

# log를 Stream에 출력
stream_handler = logging.StreamHandler()
stream_handler.setFormatter(formatter)
log.addHandler(stream_handler)


word = win32com.client.Dispatch("Word.Application")
word.visible = 0

PDF_INPUT_FILES_PATH = ".\\docs\\*.pdf"
WORD_OUTPUT_DIRECTORY_PATH = ".\\words\\"


for i, doc in enumerate(glob.glob(PDF_INPUT_FILES_PATH)):
    filename = doc.split('\\')[-1]
    in_file = os.path.abspath(doc)
    log.info(f"in_file : {in_file}")
    wb = word.Documents.Open(in_file)
    out_file = os.path.abspath(f"{WORD_OUTPUT_DIRECTORY_PATH}{filename[0:-4]}.docx")
    log.info(f"outfile : {out_file}")
    wb.SaveAs2(out_file, FileFormat=16) # file format for docx
    log.info(f"success... IDX : {i}")
    wb.Close()

word.Quit() 
log.info("정상 종료")