# Ask your documents

A chatbot that answers questions from a business's own documents (policies, manuals, FAQs) and
shows the exact passage behind every answer. When the documents don't cover a question, it says
"I couldn't find that in the documents" instead of making something up.

![Cover](docs/cover.png)

The sample documents describe a made-up gym, Harbor Fitness Club. All names and figures are fictional.

## How it works

1. **Split.** PDFs, Markdown and text files are cut into passages under their headings, so each
   passage knows which document and section it came from.
2. **Search.** BM25 keyword search picks the four most relevant passages for the question.
3. **Answer.**
   - **Claude mode:** the passages go to Claude as documents with citations turned on. Claude
     answers only from them, and each sentence of the answer links to the exact text it used.
   - **Offline mode (no API key):** returns the best-matching sentences themselves, with their source.
   In both modes, a question the documents don't cover gets an honest "not found".
4. **Evaluate.** `sample_data/qa.json` holds 20 test questions, including 2 the documents don't answer.
   `python -m docchat.evaluate` reports how often search finds the right section and how often the bot
   correctly says "not found".

Current offline scores: the right section is in the top 4 for 17 of 18 answerable questions
(ranked first for 15), and both off-topic questions get "not found". The one miss is
"Can my 15 year old son use the gym?", where the policy says "children under 16": keyword search
doesn't know those mean the same thing. Embeddings or Claude rewriting the question fix that, and
it's exactly the kind of case an evaluation set exists to catch.

## Run it

Python 3.10 or newer.

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

streamlit run app.py                                      # chat app (upload your own files in the sidebar)
python -m docchat.cli "Can I freeze my membership?"       # command line
python -m docchat.evaluate                                # scores on the test questions
pytest                                                    # tests
```

For Claude mode, sign in or set a key:

```bash
ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
```

Optional settings: `DOCCHAT_MODEL` (default `claude-opus-5-6`, which needs 30-day data retention on
your Anthropic organization; under zero data retention use `claude-opus-5-5`) and
`DOCCHAT_FALLBACKS=off` to turn off the server-side fallback for declined requests.

## Project layout

```
app.py                Streamlit chat
docchat/loader.py     load and split documents, keeping document and section names
docchat/search.py     BM25 search, no extra dependencies
docchat/answer.py     Claude answers with citations, or offline quotes
docchat/evaluate.py   test-question scoring
sample_data/          fictional documents and the test questions
tests/                pytest suite
```

## Adapting it for a real business

- Swap BM25 for embeddings and a vector database once there are thousands of pages.
- Add the client's real questions to the test set before launch, and re-run it after every change.
- Put it on a website chat widget, WhatsApp or an internal tool; hand off to a person when it can't answer.

Built by Santhosh Kumar S, AI/ML engineer.
