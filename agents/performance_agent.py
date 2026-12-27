from crewai import Agent, Task, Crew
from agents.llm_config import llm


def create_performance_agent():
    return Agent(
        role="Student Performance Analyst",
        goal="Analyze student marks and attendance",
        backstory=(
            "You are an academic performance analyst "
            "who identifies student strengths and weaknesses."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False
    )


if __name__ == "__main__":
    agent = create_performance_agent()

    task = Task(
        description=(
            "Analyze the following sample student performance:\n"
            "Machine Learning: Marks 45, Attendance 65%\n"
            "Python: Marks 85, Attendance 90%\n"
            "Mathematics: Marks 52, Attendance 70%\n"
            "Identify strengths and weak subjects. "
            "Flag marks below 60 and attendance below 75%."
        ),
        expected_output=(
            "A performance analysis highlighting strengths, "
            "weak subjects and attendance concerns."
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