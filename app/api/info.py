"""
app/api/info.py
GET /models  — list available summarisation modes and active model.
GET /examples — return sample input texts for testing.
POST /feedback — accept user ratings on summary quality.
"""
import json
import os
from datetime import datetime, timezone

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.models.model_loader import is_model_available, _resolve_device
from app.schemas.request import FeedbackRequest
from app.schemas.response import (
    ExampleItem,
    ExamplesResponse,
    FeedbackResponse,
    ModelInfo,
    ModelsResponse,
)

router = APIRouter(tags=["Info"])

FEEDBACK_LOG = "feedback_log.jsonl"


@router.get("/models", response_model=ModelsResponse, summary="List Summarisation Modes")
async def list_models() -> ModelsResponse:
    """Returns available summarisation modes and the active transformer model."""
    settings = get_settings()
    device = _resolve_device()
    return ModelsResponse(
        modes=[
            ModelInfo(
                name="extractive",
                description="Ranks and selects the most important original sentences using TF-IDF + TextRank. Fast, deterministic, no model required.",
                requires_model=False,
            ),
            ModelInfo(
                name="abstractive",
                description="Generates a rewritten, concise summary using a Seq2Seq transformer model (BART/DistilBART). Supports long-document chunking.",
                requires_model=True,
            ),
            ModelInfo(
                name="hybrid",
                description="Uses extractive pre-pass to reduce very long documents, then applies abstractive generation for the final summary.",
                requires_model=True,
            ),
        ],
        active_model=settings.MODEL_NAME if is_model_available() else "none (extractive only)",
        device=device,
    )


@router.get("/examples", response_model=ExamplesResponse, summary="Sample Input Texts")
async def get_examples() -> ExamplesResponse:
    """Returns three example texts of varying length for quick testing."""
    return ExamplesResponse(
        examples=[
            ExampleItem(
                title="Short — Climate Change (paragraph)",
                suggested_mode="extractive",
                text=(
                    "Climate change refers to long-term shifts in temperatures and weather patterns. "
                    "These shifts may be natural, but since the 1800s, human activities have been the "
                    "main driver of climate change, primarily due to the burning of fossil fuels like "
                    "coal, oil, and gas. Burning fossil fuels generates greenhouse gas emissions that "
                    "act like a blanket wrapped around the Earth, trapping the sun's heat and raising "
                    "temperatures. The main greenhouse gases causing climate change are carbon dioxide "
                    "and methane. These come from using gasoline for driving a car or coal for heating "
                    "a building, for example. Clearing land and cutting down forests can also release "
                    "carbon dioxide. Agriculture, oil and gas operations are major sources of methane "
                    "emissions. Energy, industry, transport, buildings, agriculture, and land use are "
                    "among the main sectors causing greenhouse gases."
                ),
            ),
            ExampleItem(
                title="Medium — Machine Learning (multi-paragraph)",
                suggested_mode="hybrid",
                text=(
                    "Machine learning is a branch of artificial intelligence that focuses on building "
                    "systems that learn from data and improve their performance over time without being "
                    "explicitly programmed. Traditional programming requires a developer to write explicit "
                    "rules; machine learning instead infers those rules from examples.\n\n"
                    "There are three main types of machine learning. Supervised learning trains models "
                    "on labeled datasets where input-output pairs are known. Common algorithms include "
                    "linear regression, logistic regression, decision trees, random forests, and neural "
                    "networks. Unsupervised learning works with unlabeled data and tries to find hidden "
                    "patterns or groupings, using methods such as clustering (k-means, DBSCAN) and "
                    "dimensionality reduction (PCA, t-SNE). Reinforcement learning trains an agent to "
                    "make sequential decisions by rewarding desirable behaviors and penalising undesirable "
                    "ones, forming the basis of game-playing systems and robotics.\n\n"
                    "A key challenge in machine learning is generalisation — the ability of a model to "
                    "perform well on unseen data. Overfitting occurs when a model memorises training data "
                    "rather than learning its underlying patterns. Regularisation techniques such as L1/L2 "
                    "penalties, dropout, and early stopping help prevent this. Cross-validation is a "
                    "standard method for estimating generalisation error.\n\n"
                    "Deep learning, a subfield of machine learning, uses multi-layer neural networks to "
                    "learn hierarchical representations of data. Convolutional neural networks (CNNs) "
                    "excel at image recognition. Recurrent neural networks (RNNs) and transformers "
                    "dominate natural language processing tasks. Transformers, introduced in the 2017 "
                    "paper 'Attention Is All You Need', underpin large language models such as GPT, "
                    "BERT, and T5."
                ),
            ),
            ExampleItem(
                title="Long — History of the Internet (article length)",
                suggested_mode="hybrid",
                text=(
                    "The history of the internet stretches back to the 1960s when the United States "
                    "Department of Defense funded a project called ARPANET (Advanced Research Projects "
                    "Agency Network). The goal was to create a communication network that could survive "
                    "a nuclear attack by routing data packets through multiple paths. In 1969, the first "
                    "message was sent between computers at UCLA and Stanford, though the system crashed "
                    "after just two letters.\n\n"
                    "Throughout the 1970s, ARPANET grew and researchers developed fundamental protocols. "
                    "The Transmission Control Protocol and Internet Protocol (TCP/IP) were introduced by "
                    "Vint Cerf and Bob Kahn in 1974, providing a universal standard for data transmission. "
                    "Email was invented in 1971 by Ray Tomlinson, who also introduced the @ symbol to "
                    "separate usernames from host names.\n\n"
                    "The 1980s saw the internet transition from a purely academic and military tool to a "
                    "broader network. The Domain Name System (DNS) was introduced in 1984 to translate "
                    "human-readable addresses into IP addresses. NSFNET replaced ARPANET as the backbone "
                    "of the internet in 1985, connecting universities and research institutions. By 1989, "
                    "Tim Berners-Lee at CERN proposed a hypertext system that would become the World Wide "
                    "Web, publishing the first website in 1991.\n\n"
                    "The 1990s brought explosive commercialisation. Web browsers like Mosaic (1993) and "
                    "later Netscape made the internet accessible to the general public. Internet Service "
                    "Providers (ISPs) proliferated. E-commerce emerged with Amazon (1994) and eBay (1995). "
                    "Google was founded in 1998 and quickly became the dominant search engine. The dot-com "
                    "bubble of the late 1990s saw enormous investment in internet companies, many of which "
                    "collapsed in 2000–2001.\n\n"
                    "The 2000s brought Web 2.0 — the era of user-generated content and social interaction "
                    "online. Wikipedia launched in 2001. Facebook started in 2004. YouTube in 2005. Twitter "
                    "in 2006. These platforms fundamentally changed how people consume and produce information. "
                    "Broadband internet spread widely, replacing dial-up connections, and mobile internet "
                    "access began growing rapidly following the launch of the iPhone in 2007.\n\n"
                    "By the 2010s, the internet had become a global infrastructure. Cloud computing enabled "
                    "businesses to store and process data on remote servers. The Internet of Things (IoT) "
                    "connected billions of devices. Streaming services like Netflix and Spotify disrupted "
                    "traditional media industries. Artificial intelligence and machine learning became "
                    "embedded in internet services, driving personalised recommendations, search, advertising, "
                    "and autonomous systems.\n\n"
                    "Today the internet connects over five billion people across the globe. It is the backbone "
                    "of modern commerce, communication, education, and entertainment. Challenges remain: "
                    "digital privacy, cybersecurity, misinformation, and the digital divide between "
                    "well-connected and underserved populations. Ongoing developments in 5G networks, "
                    "satellite internet (Starlink), and edge computing promise to extend connectivity further "
                    "and reshape how the internet functions in the coming decades."
                ),
            ),
        ]
    )


@router.post("/feedback", response_model=FeedbackResponse, summary="Submit Feedback")
async def submit_feedback(feedback: FeedbackRequest) -> FeedbackResponse:
    """
    Store user feedback on summary quality.
    Appends a JSON line to feedback_log.jsonl.
    """
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "rating": feedback.rating,
        "mode": feedback.mode_used,
        "comment": feedback.comment,
        "summary_snippet": feedback.summary_text[:200],
    }
    try:
        with open(FEEDBACK_LOG, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(record) + "\n")
    except Exception as exc:  # noqa: BLE001
        pass  # silently ignore write errors — feedback is best-effort

    return FeedbackResponse(message="Thank you for your feedback!")
