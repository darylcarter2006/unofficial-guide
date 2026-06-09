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
    gr.Markdown("## UNCG Unofficial Guide\nAsk anything about dining, housing, parking, or advising — answers drawn from real student sources.")

    with gr.Row():
        inp = gr.Textbox(
            label="Your question",
            placeholder='e.g. "Is Chick-fil-A always crowded?" or "What parking permit do I need if I live off campus?"',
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
            ["Is there free bus transportation for UNCG students?"],
            ["What are students saying about the food at Fountain View?"],
            ["What happens if I register for the wrong parking permit type?"],
            ["How do I find who my academic advisor is?"],
            ["What do students say about problems with on-campus dorms?"],
        ],
        inputs=inp,
    )


if __name__ == "__main__":
    demo.launch()
