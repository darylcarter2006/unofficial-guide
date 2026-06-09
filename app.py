"""
Gradio web interface for the Unofficial Guide RAG system.

Run:  python app.py
Open: http://localhost:7860
"""

import gradio as gr
from query import ask


def handle_query(question: str):
    if not question.strip():
        return "Please enter a question.", ""

    result = ask(question.strip())
    sources_text = "\n".join(f"• {s}" for s in result["sources"]) if result["sources"] else "No sources retrieved."
    return result["answer"], sources_text


with gr.Blocks(title="UNCG Unofficial Guide") as demo:
    gr.Markdown("## UNCG Unofficial Guide\nAsk anything about courses, professors, and campus life — answers drawn from real student sources.")

    with gr.Row():
        inp = gr.Textbox(
            label="Your question",
            placeholder='e.g. "Does Professor Smith curve exams?" or "Is CSC 339 project-heavy?"',
            lines=2,
        )

    btn = gr.Button("Ask", variant="primary")

    with gr.Row():
        answer_box = gr.Textbox(label="Answer", lines=8, interactive=False)
        sources_box = gr.Textbox(label="Retrieved from", lines=8, interactive=False)

    btn.click(handle_query, inputs=inp, outputs=[answer_box, sources_box])
    inp.submit(handle_query, inputs=inp, outputs=[answer_box, sources_box])

    gr.Examples(
        examples=[
            ["What do students say about Professor Smith's grading style?"],
            ["Is there a professor who gives detailed feedback on assignments?"],
            ["Does anyone curve exams in the CS department?"],
        ],
        inputs=inp,
    )


if __name__ == "__main__":
    demo.launch()
