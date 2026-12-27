import json
from crewai import Task, Crew, Process

from agents.prepare_data import prepare_data
from agents.performance_agent import create_performance_agent
from agents.recommendation_agent import create_recommendation_agent
from agents.report_agent import create_report_agent


def analyze_student(student_id, section_id):

    data = prepare_data(student_id, section_id)

    if "error" in data:
        return data

    performance_agent = create_performance_agent()
    recommendation_agent = create_recommendation_agent()
    report_agent = create_report_agent()

    performance_task = Task(
        description=(
            "Analyze this student data:\n"
            "{student_data}\n"
            "Identify strengths, weak subjects and attendance. "
            "Follow the provided flags exactly. "
            "Do not invent or change numerical values. "
            "Use short bullet points. Maximum 60 words."
        ),
        expected_output="Concise academic performance analysis.",
        agent=performance_agent
    )

    recommendation_task = Task(
        description=(
            "Provide practical recommendations for flagged subjects. "
            "Use the retrieved study materials:\n"
            "{study_material}\n"
            "Mention available sources. "
            "Label advice without sources as general guidance. "
            "Maximum 80 words."
        ),
        expected_output="Short personalized study recommendations.",
        agent=recommendation_agent,
        context=[performance_task]
    )

    report_task = Task(
        description=(
            "Generate a concise academic report using:\n"
            "{student_data}\n"
            "Include student details, statistics, strengths, "
            "weak subjects and an improvement plan. "
            "Use the analysis and recommendations. "
            "Do not invent or modify records. "
            "Use clear headings and short bullet points. "
            "Maximum 120 words."
        ),
        expected_output="A concise structured student report.",
        agent=report_agent,
        context=[
            performance_task,
            recommendation_task
        ]
    )

    crew = Crew(
        agents=[
            performance_agent,
            recommendation_agent,
            report_agent
        ],
        tasks=[
            performance_task,
            recommendation_task,
            report_task
        ],
        process=Process.sequential,
        verbose=False,
        tracing=False
    )

    student_data = {
        key: value
        for key, value in data.items()
        if key != "study_material"
    }

    result = crew.kickoff(
        inputs={
            "student_data": json.dumps(student_data),
            "study_material": json.dumps(
                data["study_material"]
            )
        }
    )

    return {
        "data": data,
        "analysis": result.tasks_output[0].raw,
        "recommendations": result.tasks_output[1].raw,
        "report": result.raw
    }


if __name__ == "__main__":

    student_id = int(input("Enter Student ID: "))

    section_id = input(
        "Enter Section: "
    ).strip().upper()

    result = analyze_student(student_id, section_id)

    if "error" in result:
        print(result["error"])

    else:
        print("\nFINAL STUDENT REPORT\n")
        print(result["report"])