from google import genai
from google.genai import types
import pathlib
from pydantic import BaseModel
import json

# OCR, 

client = genai.Client(api_key="")
pdffile = pathlib.Path("answer.pdf")


prompt = f"From the PDF file find out the question numbers and their associated answer keys, section-wise, with the section name(or the part name) and the sub section numbers."

class QuestionsAnswers(BaseModel):
    question_number: str
    answer_key: str

class SubSection(BaseModel):
    sub_section_name: str
    sub_section_contents: list[QuestionsAnswers]

class AnswerKey(BaseModel):
    section_name: str
    sub_sections: list[SubSection]

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=[
        types.Part.from_bytes(
            data=pdffile.read_bytes(),
            mime_type="application/pdf"
        ),
    ],
    config={
            "response_mime_type": "application/json",
            "response_schema": list[AnswerKey]
        }
)

# print the json string
#print(response.text)
if response.text:
    data = json.loads(response.text)
    with open("results.json", "w") as f:
        json.dump(data,f, indent=4)
        f.close()
    print("response saved to results.json")


