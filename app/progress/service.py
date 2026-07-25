"""
Shared logic for computing a student's progress summary:
- overall stats (attempts, questions answered, overall accuracy)
- per-topic breakdown (accuracy, attempts, weak-topic flag)
- full attempt history

Used by both:
- app/progress/routes.py  (student viewing their own progress)
- app/admin/routes.py     (admin viewing any student's progress)
"""

from app.models import QuizAttempt

WEAK_TOPIC_THRESHOLD = 60  # accuracy % below this is flagged as a weak area


def get_progress_summary(student_id):
    attempts = (
        QuizAttempt.query.filter_by(student_id=student_id)
        .filter(QuizAttempt.completed_at.isnot(None))
        .order_by(QuizAttempt.completed_at.desc())
        .all()
    )

    total_attempts = len(attempts)
    total_questions = sum(a.total_questions for a in attempts)
    total_correct = sum(a.score for a in attempts)
    overall_accuracy = (
        round((total_correct / total_questions) * 100, 1) if total_questions else 0
    )

    # Group attempts by topic
    topic_stats = {}
    for a in attempts:
        tid = a.topic_id
        if tid not in topic_stats:
            topic_stats[tid] = {
                "topic": a.topic,
                "attempts": 0,
                "questions": 0,
                "correct": 0,
                "last_attempted": a.completed_at,
            }
        stats = topic_stats[tid]
        stats["attempts"] += 1
        stats["questions"] += a.total_questions
        stats["correct"] += a.score
        if a.completed_at and (
            not stats["last_attempted"] or a.completed_at > stats["last_attempted"]
        ):
            stats["last_attempted"] = a.completed_at

    topic_breakdown = []
    for stats in topic_stats.values():
        accuracy = (
            round((stats["correct"] / stats["questions"]) * 100, 1)
            if stats["questions"]
            else 0
        )
        topic_breakdown.append(
            {
                "topic": stats["topic"],
                "attempts": stats["attempts"],
                "questions": stats["questions"],
                "correct": stats["correct"],
                "accuracy": accuracy,
                "is_weak": accuracy < WEAK_TOPIC_THRESHOLD,
                "last_attempted": stats["last_attempted"],
            }
        )

    # Weakest topics first, so students immediately see what needs work
    topic_breakdown.sort(key=lambda t: t["accuracy"])

    return {
        "total_attempts": total_attempts,
        "total_questions": total_questions,
        "total_correct": total_correct,
        "overall_accuracy": overall_accuracy,
        "topic_breakdown": topic_breakdown,
        "attempt_history": attempts,
    }
