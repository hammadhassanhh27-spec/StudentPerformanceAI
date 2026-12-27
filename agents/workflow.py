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
            "Analyze the following student data:\n"
            "{student_data}\n"
            "Explain strengths, weak subjects and attendance. "
            "Follow the provided flags exactly. "
            "Do not change or invent numerical values."
        ),
        expected_output="A clear student performance analysis.",
        agent=performance_agent
    )

    recommendation_task = Task(
        description=(
            "Use the performance analysis and these "
            "retrieved study materials:\n{study_material}\n"
            "Give recommendations for flagged subjects. "
            "Mention available study material sources. "
            "If material is missing, clearly label advice "
            "as general guidance."
        ),
        expected_output="Personalized learning recommendations.",
        agent=recommendation_agent,
        context=[performance_task]
    )

    report_task = Task(
        description=(
            "Create a structured academic report using "
            "the following verified data:\n{student_data}\n"
            "Combine the analysis and recommendations. "
            "Include student details, statistics, strengths, "
            "weaknesses and an improvement plan. "
            "Do not invent records or change the flags."
        ),
        expected_output="A complete student performance report.",
        agent=report_agent,
        context=[performance_task, recommendation_task]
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
        verbose=True,
        tracing=False
    )

    student_data = {
        key: value for key, value in data.items()
        if key != "study_material"
    }

    result = crew.kickoff(
        inputs={
            "student_data": json.dumps(student_data),
            "study_material": json.dumps(data["study_material"])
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

    section_id = input("Enter Section: ").strip().upper()

    result = analyze_student(student_id, section_id)

    if "error" in result:
        print(result["error"])
    else:
        print("\nFINAL STUDENT REPORT\n")
        print(result["report"])