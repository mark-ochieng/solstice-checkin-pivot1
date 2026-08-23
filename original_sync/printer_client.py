"""
Original (pre-pivot) synchronous badge printer client.

Simulates calling the venue's badge-printer vendor via a synchronous
REST API. The caller blocks until the print job's success response
comes back.
"""


class SyncBadgePrinterClient:
    def print_badge_sync(self, attendee_id):
            """
                    Simulates a blocking REST call to the printer vendor.
                            In the real system this would be something like:
                                        response = requests.post(VENDOR_URL, json={...})
                                                    response.raise_for_status()
                                                            Here we just simulate an immediate success.
                                                                    """
                                                                            print(f"[sync] Calling printer vendor for {attendee_id} ... waiting for response")
                                                                                    # Simulated network/print latency
                                                                                            return {"attendee_id": attendee_id, "status": "PRINTED"}
                                                                                            