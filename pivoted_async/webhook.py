"""
Webhook endpoint that receives print-completion callbacks from the
vendor. Looks up and updates attendees by ID, so processing order
does not matter - confirmations may arrive in any order.

Also handles:
- Failed print jobs (reverts attendee to NOT_CHECKED_IN so they can
  be rescanned, instead of leaving them stuck in PENDING forever).
  - Idempotent re-delivery (a webhook that fires twice for the same
    confirmation does not cause any incorrect state change).
    """


    class PrintWebhook:
        def __init__(self, attendees):
                self.attendees = attendees

                    def receive_confirmation(self, confirmation):
                            attendee_id = confirmation["attendee_id"]
                                    attendee = self.attendees.get(attendee_id)

                                            if attendee is None:
                                                        return "Attendee not found."

                                                                # Idempotency: if this attendee is already CHECKED_IN, a
                                                                        # duplicate/re-delivered webhook should not cause any issue.
                                                                                if attendee["status"] == "CHECKED_IN" and confirmation["status"] == "PRINTED":
                                                                                            return f"{attendee['name']} was already CHECKED_IN (duplicate webhook ignored)."

                                                                                                    if confirmation["status"] == "PRINTED":
                                                                                                                attendee["status"] = "CHECKED_IN"
                                                                                                                            return f"{attendee['name']} is now CHECKED_IN."

                                                                                                                                    if confirmation["status"] == "FAILED":
                                                                                                                                                # Revert to NOT_CHECKED_IN so the attendee can be rescanned
                                                                                                                                                            # and retried, rather than being stuck in PENDING forever.
                                                                                                                                                                        attendee["status"] = "NOT_CHECKED_IN"
                                                                                                                                                                                    return f"Print failed for {attendee['name']}. Reverted to NOT_CHECKED_IN for retry."

                                                                                                                                                                                            return "Print was not confirmed."
                                                                                                                                                                                            