# Loop Execution Protocol

## Every Round:
1. Read .goal/goal.md
2. Read .goal/state.json
3. Read .goal/acceptance.md
4. Read docs/MAC_PORT_PROGRESS.md
5. Find first uncompleted acceptance item
6. Analyze minimal change scope
7. Modify code or documentation
8. Run corresponding verification command
9. If failed: record error, continue fixing
10. If succeeded: update state
11. Update .goal/handoff.md
12. Update docs/MAC_PORT_PROGRESS.md
13. Continue next round

## Stop Condition
Only when .goal/state.json verification.final_acceptance_passed == true
