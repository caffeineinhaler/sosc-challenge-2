## AI Usage Disclosure

AI tools were used during the development of **contrib-check**, a command-line utility that extracts checkbox-based tasks from a repository's `CONTRIBUTING.md` file and provides an interactive checklist.

### AI Tools Used

- **Gemma 4 12B (Local Model):** Used to generate the initial implementation of the project.


### How AI Was Used

1. Explored the problem and developed an initial approach for extracting checklist items from Markdown files.
2. Generated the initial Python implementation using the locally installed Gemma model.
3. Used AI-assisted testing to identify issues in checklist parsing and repository file discovery.
4. Reviewed the identified issues and made corrections to the implementation.
5. Used AI assistance to improve the README and project documentation.
6. Executed the unit tests to verify the implementation.

### Testing and Verification

The project includes seven unit tests covering:

- CONTRIBUTING.md file discovery.
- GitHub fallback file discovery.
- Checklist parsing.
- Interactive checklist functionality.
- Non-interactive listing.
- State persistence.
- Separate progress tracking for different guides.

All seven unit tests passed in the local environment.

### Developer Responsibility

AI tools were used as development assistants. The generated code and suggested corrections were reviewed and tested during development.

The developer remains responsible for understanding the implementation, verifying its functionality, and ensuring that the final submission complies with the challenge requirements.

**Note:** AI assistance from both Gemma 4 12B and OpenAI Codex is disclosed transparently.