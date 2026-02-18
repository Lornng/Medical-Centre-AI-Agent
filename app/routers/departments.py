"""
Department API routes.

Provides endpoints for retrieving medical department information.
Currently uses static/mocked data - ready for Supabase integration later.
"""

from fastapi import APIRouter

from app.models.schemas import Department, DepartmentList


router = APIRouter(prefix="/departments", tags=["departments"])


# Static department data (to be replaced with Supabase later)
DEPARTMENTS = [
    Department(
        id="general-practice",
        name="General Practice",
        description="Primary healthcare services for all ages, including check-ups, vaccinations, and general medical consultations.",
        icon="stethoscope"
    ),
    Department(
        id="cardiology",
        name="Cardiology",
        description="Expert care for heart conditions, including ECGs, heart monitoring, and cardiovascular health management.",
        icon="heart"
    ),
    Department(
        id="dermatology",
        name="Dermatology",
        description="Comprehensive skin care services, including skin cancer checks, acne treatment, and cosmetic procedures.",
        icon="skin"
    ),
    Department(
        id="paediatrics",
        name="Paediatrics",
        description="Specialized healthcare for infants, children, and adolescents, including developmental checks and immunizations.",
        icon="child"
    ),
    Department(
        id="orthopaedics",
        name="Orthopaedics",
        description="Treatment for bone, joint, and muscle conditions, including sports injuries and arthritis management.",
        icon="bone"
    ),
    Department(
        id="mental-health",
        name="Mental Health",
        description="Compassionate mental health support, including counselling, therapy, and psychiatric consultations.",
        icon="brain"
    ),
]


@router.get("", response_model=DepartmentList)
async def get_departments():
    """
    Get the list of available medical departments.
    
    Returns:
        DepartmentList: List of all departments with their details
    
    Note:
        Currently uses static data. Will be connected to Supabase
        for dynamic department management in future iterations.
    """
    return DepartmentList(departments=DEPARTMENTS)


@router.get("/{department_id}", response_model=Department)
async def get_department(department_id: str):
    """
    Get details for a specific department.
    
    Args:
        department_id: The unique identifier for the department
        
    Returns:
        Department: The department details
        
    Raises:
        HTTPException: If department not found
    """
    from fastapi import HTTPException
    
    for dept in DEPARTMENTS:
        if dept.id == department_id:
            return dept
    
    raise HTTPException(status_code=404, detail="Department not found")
