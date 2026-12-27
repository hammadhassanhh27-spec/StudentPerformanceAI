import asyncio
import json

from mcp_server.client import fetch_student_data


def prepare_data(student_id, section_id):

    data = asyncio.run(
        fetch_student_data(student_id, section_id)
    )

    if "error" in data:
        return data

    if not data["performance"]:
        return {"error": "No performance records found"}

    from rag.retriever import retrieve_material

    flags = []
    study_material = {}

    for record in data["performance"]:

        subject = record["subject"]
        low_marks = record["marks"] < 60
        low_attendance = record["attendance"] < 75

        flags.append({
            "subject": subject,
            "low_marks": low_marks,
            "low_attendance": low_attendance
        })

        if low_marks or low_attendance:

            documents = retrieve_material(subject)

            study_material[subject] = [
                {
                    "source": doc.metadata.get("source"),
                    "content": doc.page_content
                }
                for doc in documents
            ]

    data["flags"] = flags
    data["study_material"] = study_material

    return data


if __name__ == "__main__":

    student_id = int(input("Enter Student ID: "))

    section_id = input("Enter Section: ").strip().upper()

    data = prepare_data(student_id, section_id)

    print(json.dumps(data, indent=4))