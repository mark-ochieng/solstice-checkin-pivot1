"""
Original (pre-pivot) check-in kiosk service.

Spec:
- Staff scan an attendee's QR code.
- App calls the badge-printer vendor SYNCHRONOUSLY via REST.
- App waits for the print job's success response before doing anything else.
- "Checked In" is shown on screen only once printing has actually succeeded.
- Duplicate-scan protection: an attendee already checked in must not get
  a second badge printed.
  """

  from printer_client import SyncBadgePrinterClient

  attendees = {
      "A001": {"name": "Alice", "status": "NOT_CHECKED_IN"},
          "A002": {"name": "Brian", "status": "NOT_CHECKED_IN"},
              "A003": {"name": "Carol", "status": "NOT_CHECKED_IN"},
              }

              printer = SyncBadgePrinterClient()


              def check_in(attendee_id):
                  attendee = attendees.get(attendee_id)

                      if attendee is None:
                              return "Attendee not found."

                                  if attendee["status"] == "CHECKED_IN":
                                          return f"{attendee['name']} is already checked in. No duplicate badge."

                                              # Blocking call - nothing else happens until this returns.
                                                  result = printer.print_badge_sync(attendee_id)

                                                      if result["status"] == "PRINTED":
                                                              attendee["status"] = "CHECKED_IN"
                                                                      return f"{attendee['name']} is now CHECKED_IN."

                                                                          return f"Print failed for {attendee['name']}."


                                                                          if __name__ == "__main__":
                                                                              print(check_in("A001"))
                                                                                  print(check_in("A002"))
                                                                                      print(check_in("A003"))

                                                                                          # Duplicate scan test
                                                                                              print(check_in("A001"))

                                                                                                  print("\nFinal attendee statuses:")
                                                                                                      for attendee_id, attendee in attendees.items():
                                                                                                              print(attendee_id, attendee)
                                                                                                              