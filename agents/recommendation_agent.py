from crewai import Agent, Task, Crew
from agents.llm_config import llm


def create_recommendation_agent():
    return Agent(
        role="Learning Recommendation Specialist",
        goal="Provide personalized study recommendations",
        backstory=(
            "You are an academic mentor who helps students "
            "improve their performance using study materials."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False
    )


if __name__ == "__main__":
    from rag.retriever import retrieve_material

    subject = "Machine Learning"

    documents = retrieve_material(subject)

    material = "\n\n".join(
        doc.page_content for doc in documents
    )

    agent = create_recommendation_agent()

    task = Task(
        description=(
            f"Subject: {subject}\n"
            "Student marks: 45\n"
            "Attendance: 65%\n\n"
            f"Retrieved study material:\n{material}\n\n"
            "Provide five practical recommendations "
            "based on the retrieved material."
        ),
        expected_output=(
            "Five personalized study recommendations."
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