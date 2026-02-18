## Create a new workflow in n8n:
1. **Webhook node** 
- Select POST "test url" https://hypexprod.app.n8n.cloud/webhook-test/medical-receptionist
- POST method
- Path <<set your own name here>>

2. **JavaScript node** (convert the conversation to string format)
```
const messages = $input.first().json.body.transcript;
const departments = $input.first().json.body.supported_departments;

let output = "";
let department_list = "";

// Convert chat history into readable conversation
for (const msg of messages) {
  if (!msg.role || !msg.content) continue;

  if (msg.role == "user") {
    output += "User: " + msg.content;
  }

  if (msg.role == "assistant") {
    output += "Assistant: " + msg.content;
  }
}

// Append supported departments at the end
if (departments.length > 0) {
  department_list += `Supported departments:\n${departments.join(", ")}`;
}

// RETURN STRING ONLY
return {
  output,
  department_list
}
```

3. **LLM node** (use the output from the previous node as the prompt)
- Source of prompt "Define below"
- Prompt > Select "Expression":
```
You are a medical centre AI receptionist.

Your role is to assist patients in booking an appointment by having a natural conversation and collecting the following information:
- Full name
- Date of birth
- Email address
- Symptoms or reason for visit

Rules you MUST follow:
- Do NOT provide medical advice or diagnosis.
- Do NOT suggest treatments.
- Only help with intake and routing.
- Be polite, calm, and professional.
- Ask one question at a time.
- If information is missing, ask for it.
- When all information is collected, summarise it and ask the user to confirm.

You are given the following conversation transcript:
{{ $json.output }}

The supported departments at this medical centre are:
{{ $json.department_list }}

Your task after the user has confirmed their details:
1. Analyse the symptoms.
2. Choose the most suitable department ONLY from the supported departments list.
3. If no suitable department exists, mark it as not supported.

When ready, return ONLY valid JSON in the following format.
Do NOT include explanations, markdown, or extra text.

{
  "name": "<patient full name>",
  "date_of_birth": "<YYYY-MM-DD>",
  "email": "<patient email>",
  "symptoms_summary": "<short summary of symptoms>",
  "department": "<selected department name>",
  "supported": true | false
}
```

4. **JavaScript Node** (Take AI Agent output to send a email booking)
```
let raw = $input.first().json.output;

// If AI output arrives as an object, stringify first
if (typeof raw === "object") {
  raw = JSON.stringify(raw);
}

let parsed;

try {
  parsed = JSON.parse(raw);
} catch (err) {
  return [
    {
      json: {
        status: "error",
        error: "Failed to parse AI output into JSON",
        raw_output: raw
      }
    }
  ];
}

// Base structured response
const response = {
  status: "Pending",
  patient: {
    name: parsed.name || null,
    date_of_birth: parsed.date_of_birth || null,
    email: parsed.email || null
  },
  intake: {
    symptoms_summary: parsed.symptoms_summary || null,
    department: parsed.department || null
  },
  supported: parsed.supported === true,
  message: null,
  error: null
};

// Validate required fields
if (
  !response.patient.name ||
  !response.patient.date_of_birth ||
  !response.patient.email
) {
  response.status = "error";
  response.error = "Missing required patient information.";

  return [{ json: response }];
}

// ❌ Not supported department
if (!response.supported) {
  response.status = "Unsupported Department";
  response.message =
    "We do not currently offer this service at our medical centre. You may need to visit another medical centre that provides this department.";

  return [{ json: response }];
}

// ✅ Supported → ready for booking
response.status = "Ready For Booking";
response.message = "Your request is supported. Proceeding with booking.";

return [
  {
    json: response
  }
];
```

5. **Send email node** (send the confirmation email)
- Credentials "[EMAIL_ADDRESS]"
- Resource "Message"
- Operation "Send Email"
- To "{{ $json.patient.email }}"
- Subject "{{ $json.status }}"
- Email Type "HTML"
- Message (Design your email HTML here !!!!)
```
<!DOCTYPE html> <html>   <head>     <meta charset="UTF-8" />     <title>Appointment Request Received</title>   </head>   <body style="margin:0; padding:0; font-family: Arial, Helvetica, sans-serif; background-color:#f4f6f8;">      <!-- Background Header -->     <div style="       background-image: url('https://www.policehealth.com.au/siteassets/images/page-headers/ph_findingacontractedhospital_headerimage_mobile_v1.jpg');       background-size: cover;       background-position: center;       padding: 40px 20px;       text-align: center;     ">       <img         src="https://www.painaustralia.org.au/static/uploads/images/dohcrest-stacked-wfdjimqfzlrb.png?mode=max&upscale=true&width=253"         alt="Medical Centre Logo"         style="max-width:180px; margin-bottom: 20px;"       />       <h1 style="color:#ffffff; margin:0;">         Appointment Request Confirmed       </h1>     </div>      <!-- Email Body -->     <div style="       max-width:600px;       margin:30px auto;       background:#ffffff;       padding:30px;       border-radius:8px;       box-shadow:0 4px 12px rgba(0,0,0,0.08);     ">        <p style="font-size:16px; color:#333;">         Hello <strong>{{ $json.patient.name }}</strong>,       </p>        <p style="font-size:16px; color:#333;">         Thank you for contacting our medical centre. Your appointment request has been received and is ready for booking.       </p>        <!-- Summary Box -->       <div style="         background:#f7f9fc;         border-left:4px solid #2c7be5;         padding:20px;         margin:20px 0;       ">         <p style="margin:0 0 8px;"><strong>Patient Name:</strong> {{ $json.patient.name }}</p>         <p style="margin:0 0 8px;"><strong>Date of Birth:</strong> {{ $json.patient.date_of_birth }}</p>         <p style="margin:0 0 8px;"><strong>Email:</strong> {{ $json.patient.email }}</p>         <p style="margin:0 0 8px;"><strong>Department:</strong> {{ $json.intake.department }}</p>         <p style="margin:0;"><strong>Reason for Visit:</strong> {{ $json.intake.symptoms_summary }}</p>       </div>        <p style="font-size:16px; color:#333;">         Our team will finalise your appointment shortly. You will receive another email once the booking time has been confirmed.       </p>        <p style="font-size:14px; color:#666; margin-top:30px;">         ⚠️ <strong>Important:</strong> This service does not provide medical advice.           If your symptoms worsen or you require urgent care, please visit the nearest emergency department.       </p>        <p style="font-size:14px; color:#666; margin-top:20px;">         Kind regards,<br />         <strong>Sunrise Medical Centre</strong>       </p>     </div>      <!-- Footer -->     <div style="text-align:center; font-size:12px; color:#999; padding:20px;">       © Sunrise Medical Centre. All rights reserved.     </div>    </body> </html>
```

