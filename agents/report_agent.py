from crewai import Agent, Task, Crew
from agents.llm_config import llm


def create_report_agent():
    return Agent(
        role="Academic Report Generator",
        goal="Generate a structured student performance report",
        backstory=(
            "You are an academic reporting specialist "
            "who combines performance analysis and learning "
            "recommendations into clear student reports."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False
    )


if __name__ == "__main__":
    agent = create_report_agent()

    task = Task(
        description=(
            "Generate a report using the following data:\n"
            "Student: Ali Ahmed\n"
            "Semester: 1\n"
            "Average Marks: 60.67\n"
            "Average Attendance: 75%\n"
            "Strong Subject: Python\n"
            "Weak Subjects: Machine Learning, Mathematics\n"
            "Recommendations: Practice numerical problems, "
            "revise core concepts and improve attendance.\n"
            "Use clear headings and do not invent data."
        ),
        expected_output=(
            "A structured academic report containing student "
            "details, performance summary, strengths, "
            "weaknesses, recommendations and conclusion."
        ),
        agent=agent
    )

    crew = Crew(
        agents=[agent],
        tasks=[task],
        verbose=True
    )

    result = crew.kickoff()
    print(result.raw)