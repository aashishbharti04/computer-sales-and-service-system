"""Faithful reproduction of the original school-project CLI, but plumbed through
the safe services layer (no string-concatenated SQL, no hardcoded credentials).

Behaviorally identical to legacy/original_main.py: a single menu choice, exit
on completion, same prompts and same response strings.
"""

from __future__ import annotations

import sys

from ..db import session_scope
from ..models import ComplaintKind
from ..schemas import ComplaintCreate, RatingCreate, SaleCreate, ServiceRequestCreate
from ..services import (
    create_complaint,
    create_rating,
    create_sale,
    create_service_request,
    init_db_for_dev,
    list_ratings,
)


def main() -> int:
    init_db_for_dev()
    print("")
    print("")
    print("         COMPUTER SALES AND SERVICE SYSTEM")
    print("")
    print("")
    print("1.to buy computer parts")
    print("2.to ask for computer service")
    print("3.problem with our sales or service")
    print("4.to see various comments and ratings on our software")
    print("5.exit")
    print("")
    choice = int(input("enter your choice:"))

    if choice == 1:
        print("")
        print("     COMPUTER SALES")
        print("")
        cust_name = str(input("please enter your name:"))
        phno = str(input("please enter your phone number:"))
        email = str(input("please enter your e-mail id:"))
        address = str(input("please enter your address:"))
        part = str(input("please enter the type of computer part you need:"))
        with session_scope() as s:
            sale = create_sale(
                s,
                SaleCreate(
                    customer_name=cust_name, phone=phno, email=email, address=address, part=part
                ),
            )
            sale_id = sale.id
        print("")
        print("   RATING AND COMMENT")
        rating = int(input("please enter the ratings out of 10 for our software :"))
        comment = str(input("please comment on our software :"))
        print("")
        print("")
        print("")
        if rating < 5:
            print("sorry for our poor performance next time we will be good enough")
        else:
            print("thanks for rating us next time we will be even better")
        with session_scope() as s:
            create_rating(
                s,
                RatingCreate(
                    rating=rating,
                    comment=comment,
                    customer_name=cust_name,
                    phone=phno,
                    email=email,
                    sale_id=sale_id,
                ),
            )
        print("")
        print(
            "             thank you dear customer",
            cust_name,
            "your computer part Will be delivered to you shortly and you can pay cash to the delivery boy",
        )

    elif choice == 2:
        print("")
        print("     COMPUTER SERVICE")
        print("")
        name = str(input("please enter your name:"))
        phno = str(input("please enter your phone number:"))
        email = str(input("please enter your e-mail id:"))
        address = str(input("please enter your residential address:"))
        service = str(input("please enter the service you want:"))
        with session_scope() as s:
            req = create_service_request(
                s,
                ServiceRequestCreate(
                    customer_name=name, phone=phno, email=email, address=address, service=service
                ),
            )
            req_id = req.id
        print("")
        print("")
        print("     RATINGS AND COMMENT")
        rating = int(input("please enter the ratings out of 10 :"))
        comment = str(input("please comment on our software :"))
        print("")
        if rating < 5:
            print("sorry for our poor performance next time we will be good enough")
        else:
            print("thanks for rating us next time we will be even better")
        with session_scope() as s:
            create_rating(
                s,
                RatingCreate(
                    rating=rating,
                    comment=comment,
                    customer_name=name,
                    phone=phno,
                    email=email,
                    service_request_id=req_id,
                ),
            )
        print("")
        print("")
        print(
            "           thank you dear custmer",
            name,
            "the service you asked will be done to your computer parts shortly and cash on delivery",
        )

    elif choice == 3:
        print("")
        print("       PROBLEM WITH SOFTWARE")
        print("")
        print("")
        print("1.problem with sales")
        print("2.problem with service")
        print("3.problem with dor delivary boy or service boy")
        print("")
        a = int(input("please enter your choice:"))
        print("")
        kind_map = {1: ComplaintKind.sales, 2: ComplaintKind.service, 3: ComplaintKind.delivery}
        kind = kind_map.get(a)
        if kind is None:
            print("invalid sub-choice")
            return 0
        cus_name = str(input("please enter your name:"))
        phno1 = str(input("please enter your phone no:"))
        staff_label = {
            ComplaintKind.sales: "please enter the name of the sales boy whom you dealed with:",
            ComplaintKind.service: "please enter the name of the service boy you dealed with:",
            ComplaintKind.delivery: "please enter the boys name:",
        }[kind]
        staff = str(input(staff_label))
        prob_label = {
            ComplaintKind.sales: "please enter your problem:",
            ComplaintKind.service: "please enter the problem you face:",
            ComplaintKind.delivery: "please enter the problem you have faced",
        }[kind]
        prob = str(input(prob_label))
        print("")
        apologies = {
            ComplaintKind.sales: "      sorry for the problem sire/madam we will ensure that this does not happen next time thank you",
            ComplaintKind.service: "       sorry for the problem sire/madam we will ensure that this does not happen next time . thank you",
            ComplaintKind.delivery: "        sorry for the promlem sire/madame we see to it that the boy gets penalized severely.thank you",
        }
        print(apologies[kind])
        with session_scope() as s:
            create_complaint(
                s,
                ComplaintCreate(
                    kind=kind,
                    customer_name=cus_name,
                    phone=phno1,
                    staff_name=staff,
                    description=prob,
                ),
            )

    elif choice == 4:
        # Original behavior: `for i in a:` iterated the columns of the first
        # rating row and printed each one. Body was cut off in the .docx, so we
        # restore the most likely intent.
        with session_scope() as s:
            ratings = list_ratings(s, limit=1)
        if ratings:
            r = ratings[0]
            for value in (r.phone, r.email, r.rating, r.comment):
                print(value)
        else:
            print("(no ratings yet)")

    elif choice == 5:
        pass

    return 0


if __name__ == "__main__":
    sys.exit(main())
