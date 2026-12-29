# AI-Based Placement Training App - Aptitude Syllabus Seeder

import json
from sqlalchemy.orm import Session

from app.models import SyllabusQuestion, SyllabusTopic
from app.syllabus_data_logical_verbal import LOGICAL_TOPICS, VERBAL_TOPICS
from app.syllabus_data_quant import QUANT_TOPICS

CATEGORY_META = [
    {
        "name": "Quantitative Aptitude",
        "description": "Master core numerical problem-solving, arithmetic shortcuts, probability, and data analysis.",
    },
    {
        "name": "Logical Reasoning",
        "description": "Sharpen pattern recognition, analytical deduction, seating puzzles, and critical reasoning.",
    },
    {
        "name": "Verbal Ability",
        "description": "Build placement-ready vocabulary, grammar precision, reading comprehension, and sentence flow.",
    },
]

ALL_SYLLABUS_TOPICS = QUANT_TOPICS + LOGICAL_TOPICS + VERBAL_TOPICS


def seed_syllabus(db: Session) -> None:
    """Idempotently seed all 26 aptitude syllabus topics and their MCQs."""
    existing_topics = {t.slug: t for t in db.query(SyllabusTopic).all()}

    for item in ALL_SYLLABUS_TOPICS:
        topic = existing_topics.get(item["slug"])
        if topic is None:
            topic = SyllabusTopic(
                slug=item["slug"],
                title=item["title"],
                category=item["category"],
                description=item["description"],
                difficulty_level=item["difficulty_level"],
                estimated_minutes=item["estimated_minutes"],
                order_index=item["order_index"],
                overview=item["overview"],
                key_concepts=json.dumps(item["key_concepts"]),
                formulas=json.dumps(item["formulas"]),
                worked_examples=json.dumps(item["worked_examples"]),
                tips=json.dumps(item["tips"]),
            )
            db.add(topic)
            db.flush()
            existing_topics[item["slug"]] = topic

        existing_q_count = (
            db.query(SyllabusQuestion)
            .filter(SyllabusQuestion.topic_id == topic.id)
            .count()
        )
        if existing_q_count == 0:
            for q in item["questions"]:
                db.add(
                    SyllabusQuestion(
                        topic_id=topic.id,
                        question=q["question"],
                        option_a=q["option_a"],
                        option_b=q["option_b"],
                        option_c=q["option_c"],
                        option_d=q["option_d"],
                        correct_answer=q["correct_answer"],
                        explanation=q["explanation"],
                        difficulty_level=q["difficulty_level"],
                    )
                )

    db.commit()
