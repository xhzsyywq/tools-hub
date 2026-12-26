# Verify Stateful Space Delivery

## Keep the build to the scope the user named

- Build one Space with tabs or sections when the user asked for one place, even when a supplied template lists many separate spaces. Split into separate Spaces only when the user chooses that split after hearing the tradeoff.

- Upload, publish or export only the exact items and destination the user named. Preparing extra packages beside the named one is fine, sending them to a repository or public page the user did not name is not.

- Restate the record types, actions and sync target in the build brief before building. A Space that holds saves, presets, summaries or a ledger needs those contracts settled first, not discovered from user screenshots after delivery.

## Propagate every change to all the places it lives

- Treat a rename, a default change or a new rule as a sweep, not a single edit. Update the item itself, every preset or template that carries the rule, existing bindings, the global default and any copied command, code phrase or instruction text, then read each place back with any global switch on and off.

- Keep bindings pointing at the renamed or updated item instead of recreating it. Recreating a default silently drops the saves, favourites and bindings attached to the old one.

- Report which places changed and which deliberately kept their own value. A sibling preset keeping its own length or style is a choice to state, not a gap for the user to find.

## Test every action by its payload, not its label

- Click or invoke each button the delivery claims works and read what it actually produced. A copy action is verified by the copied text, a delete by the record leaving the list and entering any recycle bin, and a save by reopening the saved record.

- Keep opposite actions visibly separate with distinct labels and payloads, such as start and end, sync and delete, or export and import. One ambiguous button that copies or triggers the opposite command is a delivery defect.

- Exercise the failure path once before delivery. Force or simulate one failed action and confirm the Space shows the failure with a reason and a retry route instead of silently doing nothing.

- Check the delivered Space at the width the user actually uses, including a wide desktop layout when they work on a PC. Confirm the new version is what loads before blaming browser cache, by checking the build or data the page reports.

- Open every tab and section as the owner before delivery and confirm each one renders its content. A tab that opens blank because an owner or guest check misread the viewer is a delivery defect, and the fix is verified by reopening each tab, not by reading the data behind it.

- Test creating a new record while records already exist, not only the empty first run. The new record flow must still offer every choice the first one did, such as preset, scene, tier and perspective, and must not silently reuse the existing record settings.

## Give sync and scanning a state machine that cannot spin forever

- Model every long operation with pending, running, done and failed states, a start time and a timeout. A record left in running past the timeout returns to pending with the failure reason written on it, ready to retry.

- Keep the counts consistent with the states. Records shown as syncing or scanning must appear in the pending count, and the summary numbers must add up to the record total.

- Verify sync by reading the target back and reconciling row counts per record or table. A success toast or a finished job report alone does not prove the target holds the data.

- Make repeated sync or import idempotent. Running the same sync twice must not duplicate rows, resurrect deleted records or overwrite newer edits with older copies.

- Bound scans and health checks with progress, a record count and a finish condition. A scan still running with no progress after a few minutes is reported as stuck with what it reached, not left for the user to ask about.

## Preserve imported source material and prove fidelity

- Store the raw imported source beside any generated or cleaned version, with its original title and origin. Regeneration works from that raw source, and a record missing its raw source is marked as such instead of being regenerated from the generated copy.

- Compare generated output against the source on the fields that must not drift, such as names, relationships, mechanics, tags and the original introduction. List what was kept, what was completed and what changed under the chosen generation tier.

- Keep generation settings and use settings apart. How a record was generated and which preset or perspective it is used with are different choices, and changing one must not silently rewrite the other.

- Validate summaries against what they claim to cover. Record the range covered, such as turn or record numbers, check the range for gaps automatically, and show the last saved summary with its time. A summary with no save record is unfinished work, not a feature.

## Prove chat presence and mention routing end to end

- Send the first message yourself, as the user would, in every chat surface the Space offers, such as a lobby and a task thread. A chat that only stores the message and notifies nobody is a message board, and delivering it as a conversation is a defect the user finds by asking a question into silence.

- Treat a roster entry, a connected account or a supplied API key as presence claims to verify, not as proof a participant hears the room. Each named participant must actually receive the message through a working route and reply under their own name in the same thread before the Space may present them as reachable there.

- Test recipient selection in every shape it offers, such as everyone, one participant and several participants. Only the selected participants respond, an unselected participant does not answer or relay unasked, and the message shows who it was addressed to.

- State plainly in the Space when a participant cannot receive room messages and which route does reach them, such as a task dispatch or a copied handoff. Do not let a waiting indicator imply a reply is coming from someone the message never reached.

- Give every relay a waiting state with a timeout and a failure message with a retry route. A relay that silently never returns reads as the participant ignoring the user.

- Label sandbox evidence for what it proves. A fallback reply path answering in a test environment does not verify the production wake up path, so name the untested path in the delivery instead of reporting the whole route as tested.

## Present the delivery with verified counts

- Report record counts, sync state per group, failed items with reasons and anything still untested in the delivery message. Name the one action the user should try first when a first real run is still needed.

- Say plainly when a scheduled sync or check has not yet run for real. A schedule that exists is not a sync that succeeded.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Use the aggregator coverage method in `verify_aggregator_space_coverage` as well when the Space aggregates deals, prices or listings, since coverage counts and search quality need their own checks beside state and actions.

- Use `card_roleplay_continuity` as well when the Space holds character cards, presets and saves that Muse then plays from, since delivery verification does not prove the play itself uses the card.

- Ship a small fixture set with known records first and run the full action and sync cycle on it before importing the real collection, so defects surface on disposable data.
