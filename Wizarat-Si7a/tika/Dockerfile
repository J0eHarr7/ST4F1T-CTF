FROM eclipse-temurin:17-jre

WORKDIR /tika

RUN apt-get update && apt-get install -y wget zip

# Download Tika Server 3.2.1 directly from Apache archive
RUN wget https://archive.apache.org/dist/tika/2.9.2/tika-server-standard-2.9.2.jar -O tika-server-original.jar


# Remove Woodstox classes from the jar - this makes it fall back to JDK StAX = VULNERABLE
RUN zip -d tika-server-original.jar \
    "com/ctc/wstx/*" \
    "META-INF/services/javax.xml.stream.XMLInputFactory" \
    && mv tika-server-original.jar tika-server.jar

RUN echo "ST4F1T{W1z4r4t_s17a_7ACHAK}" > /tmp/flag.txt

EXPOSE 9998

CMD ["java", "-jar", "tika-server.jar", "-h", "0.0.0.0"]