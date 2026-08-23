"""
Simulated badge printer. Represents the vendor's print worker that
consumes queued print requests and eventually calls back via webhook.
Can simulate failures for testing failed-print handling.
"""


class BadgePrinter:
    def print_badge(self, print_request, force_fail=False):
            attendee_id = print_request["attendee_id"]

                    if force_fail:
                                print(f"Badge printing FAILED for attendee {attendee_id}")
                                            return {
                                                            "print_request_id": print_request["print_request_id"],
                                                                            "attendee_id": attendee_id,
                                                                                            "status": "FAILED",
                                                                                                        }

                                                                                                                print(f"Badge printing completed for attendee {attendee_id}")
                                                                                                                        return {
                                                                                                                                    "print_request_id": print_request["print_request_id"],
                                                                                                                                                "attendee_id": attendee_id,
                                                                                                                                                            "status": "PRINTED",
                                                                                                                                                                    }
                                                                                                                                                                    