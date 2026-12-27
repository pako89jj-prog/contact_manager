### Exercise: Contact Manager

from sqlalchemy import create_engine, String, Boolean, Integer, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session
from typing import Optional 

engine = create_engine("sqlite:///:memory:", echo=False)

class Base(DeclarativeBase):
    pass

# Contact Model (provided)
class Contact(Base):
    __tablename__ = "contacts"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    favorite: Mapped[bool] = mapped_column(Boolean, default=False)
    
    def __repr__(self) -> str:
        fav = "[fav]" if self.favorite else ""
        return f"<Contact {self.name} <{self.email}>{fav}"
    
# Create Tables
Base.metadata.create_all(engine)

#--- Functions ---

def get_by_email(session: Session, email: str) -> Optional[Contact]:
    return session.scalars(select(Contact).where(Contact.email == email)).first()

def add_contact(name: str, email: str, phone: str = None) -> Contact:
    """Insert a contact. Raises ValueError if the email already exists."""
    with Session(engine) as session:
        if get_by_email(session, email):
            raise ValueError (f"A contact with email {email} already exists.")
        contact = Contact(name=name, email=email, phone=phone)
        session.add(contact)
        session.commit()
        session.refresh(contact)
        return contact
    
def list_contacts() -> list:
    """Return all contacts ordered by name."""
    with Session(engine) as session:
        return list(session.scalars(select(Contact).order_by(Contact.name)))
    
def find_contact(email: str) -> Optional[Contact]:
    """Return the contact with this email, or None."""
    with Session(engine) as session:
        return get_by_email(session, email)
    
def update_phone(email: str, new_phone: str) -> bool:
    """Update a phone number. Returns False if the contact is not found."""
    with Session(engine) as session:
        contact = get_by_email(session, email)
        if contact is None:
            return False
        contact.phone = new_phone 
        session.commit()
        return True 
    
def toggle_favorite(email: str) -> bool:
    """Flip favorite and return the new value. Raise ValueError if not found."""
    with Session(engine) as session:
        contact = get_by_email(session, email)
        if contact is None:
            raise ValueError(f"No contact with email {email}")
        contact.favorite = not contact.favorite
        new_value = contact.favorite
        session.commit()
        return new_value
    
def delete_contact(email: str) -> bool:
    """Delee a contact. Returns True if one was removed."""
    with Session(engine) as session:
        contact = get_by_email(session, email)
        if contact is None:
            return False
        session.delete(contact)
        session.commit()
        return True
    
# ── Test block ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Add contacts
    print("Adding contacts...")
    c1 = add_contact("Alice Chen",   "alice@example.com",  "555-0101")
    c2 = add_contact("Bob Martinez", "bob@example.com")
    c3 = add_contact("Carol Singh",  "carol@example.com",  "555-0303")
    print(f"  Created: {c1}, {c2}, {c3}")
    add_contact("David Okafor", "david@example.com", "555-0404")
    add_contact("Eve Brown", "eve@example.com")

    # List all
    print("\nAll contacts:")
    for c in list_contacts():
        print(f"  {c}")

    # Find by email
    print("\nFind alice@example.com:")
    found = find_contact("alice@example.com")
    print(f"  {found}")

    # Update phone
    print("\nUpdate Bob's phone:")
    update_phone("bob@example.com", "555-9999")
    print(f"  {find_contact('bob@example.com')}")

    # Toggle favorite
    print("\nMark Alice as favorite:")
    new_val = toggle_favorite("alice@example.com")
    print(f"  favorite is now: {new_val}")
    print(f"  {find_contact('alice@example.com')}")

    # Delete
    print("\nDelete Carol:")
    delete_contact("carol@example.com")
    print("Remaining contacts:")
    for c in list_contacts():
        print(f"  {c}") 