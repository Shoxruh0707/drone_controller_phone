"""Build Report-Draft.pdf. Run with uv run --with reportlab python make_report.py."""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parent
NAVY = colors.HexColor('#173044')
TEAL = colors.HexColor('#21675e')
MUTED = colors.HexColor('#496171')
styles = getSampleStyleSheet()
styles.add(ParagraphStyle('ProjectTitle', fontName='Helvetica-Bold', fontSize=25, leading=30, textColor=NAVY, spaceAfter=11))
styles.add(ParagraphStyle('Kicker', fontName='Helvetica-Bold', fontSize=9, leading=12, textColor=TEAL, spaceAfter=8))
styles.add(ParagraphStyle('Section', fontName='Helvetica-Bold', fontSize=13, leading=17, textColor=NAVY, spaceBefore=10, spaceAfter=6))
styles.add(ParagraphStyle('Copy', fontSize=10, leading=14, textColor=NAVY, spaceAfter=7))
styles.add(ParagraphStyle('Cell', fontSize=8.4, leading=11, textColor=NAVY))
styles.add(ParagraphStyle('HeadCell', fontName='Helvetica-Bold', fontSize=8.4, leading=11, textColor=colors.white))
styles.add(ParagraphStyle('Caption', fontSize=8.5, leading=12, textColor=MUTED, spaceBefore=5, spaceAfter=3))


def paragraph(text, style='Copy'):
    return Paragraph(text, styles[style])


def table(rows, widths):
    data = [[paragraph(cell, 'HeadCell' if i == 0 else 'Cell') for cell in row] for i, row in enumerate(rows)]
    result = Table(data, colWidths=widths, repeatRows=1, hAlign='LEFT')
    result.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#edf4f5'), colors.white]),
        ('LEFTPADDING', (0, 0), (-1, -1), 8), ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 6), ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    return result


def footer(canvas, doc):
    canvas.setStrokeColor(colors.HexColor('#ccd9df'))
    canvas.line(48, 39, A4[0] - 48, 39)
    canvas.setFillColor(MUTED)
    canvas.setFont('Helvetica', 8)
    canvas.drawString(48, 26, 'SOC3050  /  TRACK B  /  REPORT DRAFT')
    canvas.drawRightString(A4[0] - 48, 26, str(doc.page))


def main():
    doc = SimpleDocTemplate(str(ROOT / 'Report-Draft.pdf'), pagesize=A4, leftMargin=48,
                            rightMargin=48, topMargin=46, bottomMargin=55,
                            title='Wi-Fi Drone Controller - SOC3050 Report Draft')
    story = [paragraph('SOC3050 EMBEDDED SYSTEMS  /  TRACK B: DRONE', 'Kicker'),
             paragraph('Wi-Fi Drone Controller', 'ProjectTitle'),
             paragraph('<b>Team:</b> Add names and student IDs before submitting.'),
             paragraph('An Android phone commands a simulated quadcopter over local Wi-Fi. The STM32 executes takeoff, horizontal position hold, and landing. The PC station displays a third-person view using live firmware telemetry.'),
             paragraph('System architecture', 'Section'),
             paragraph('<b>Android controller</b> → TCP port 4000 over Wi-Fi → <b>Wokwi serial link</b> → <b>STM32 flight firmware</b>. The simulated STM32 runs both the flight computer and the aircraft model. Telemetry returns to the phone and the Python station. The 3D view uses simulated position and estimated heading. The model stays level because roll and pitch are absent from the current telemetry.'),
             table([
                 ['Task', 'Priority / activation', 'Work'],
                 ['World', '5 / 100 Hz', 'Advance aircraft physics and simulated sensors.'],
                 ['Control', '4 / 50 Hz', 'Estimate state, apply flight control and evaluate failsafes.'],
                 ['Link', '3 / UART input', 'Check frame checksum and range, update flight commands, send ACK.'],
                 ['Telemetry', '2 / 5 Hz', 'Publish position, simulator truth, and events.'],
                 ['UI', '1 / 50 Hz', 'Read local inputs and refresh the OLED at 10 Hz.'],
             ], [85, 124, 278]),
             Spacer(1, 9),
             paragraph('The world and flight states have separate mutexes. The control task runs ahead of serial output and display work. Phone control state and expiry are owned by the flight logic under the flight-state lock.'),
             ]
    story.append(paragraph('Demo evidence', 'Section'))
    story.append(paragraph('Add a screenshot from the actual phone-controlled flight showing the third-person station view and visible flight status.', 'Caption'))

    story.extend([PageBreak(), paragraph('VERIFICATION AND MEASUREMENT', 'Kicker'),
                  paragraph('Results and submission checks', 'ProjectTitle'),
                  table([
                      ['Requirement / limit', 'Measured or observed', 'Method / status'],
                      ['Phone command round trip', 'Phone sent stats; STM32 returned step cost.', 'Physical phone TCP client / verified'],
                      ['Phone-driven takeoff and hover', 'TAKEOFF and HOLD observed using a TCP test client.', 'Wokwi / verified; repeat with Android UI'],
                      ['Horizontal stick -100 to 100', 'Valid input moved the setpoint; 101 was refused.', 'Pure-C host test / verified'],
                      ['Link loss: land after 1.0 s simulated time', 'Host test stayed in HOLD before timeout and entered LAND afterward. Wokwi emitted PHONE_LOST and later DISARMED.', 'Host + Wokwi / verified behavior; record exact demo timing'],
                      ['Track B: settling time, overshoot, worst attitude error', 'No final measurements recorded in this package.', 'Pending'],
                      ['Firmware flash / RAM', '30,548 B flash / 10,880 B RAM.', 'ARM link map / measured'],
                  ], [138, 208, 141]),
                  paragraph('Faults', 'Section'),
                  paragraph('<b>Phone drops:</b> the controller starts a controlled descent. <b>Stick is out of range:</b> the parser refuses it and does not refresh the timer. <b>Fence breach:</b> the existing flight computer returns to launch. The recommended live fault is disconnecting the phone while hovering.'),
                  paragraph('What remains before hand-in', 'Section'),
                  paragraph('Run and record the complete physical-phone app demo. Record a step response, maximum attitude error, wall-clock and simulated fault-response time, and stats after at least 60 seconds of use. Fill in the timing budget, highest stack use by task, idle measurement, and register/part references. Prepare the one-slide results summary. Verify a fresh clone, then tag the approved commit final and submit it with the finished PDF.'),
                  paragraph('AI use and evidence', 'Section'),
                  paragraph('Codex assisted with implementing and testing the Android app, firmware protocol and failsafe, 3D station view, and preparation of this package. Add the team\'s own validation and changes before submission. The evidence folder contains build and test output. Course requirements come from SOC3050 Lesson 19, Lab B4-B6 and Slides 23-25.')])
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


if __name__ == '__main__':
    main()
