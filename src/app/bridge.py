import time
import paho.mqtt.client as mqtt
from kafka import KafkaProducer
from kafka.admin import KafkaAdminClient, NewTopic
from kafka.errors import TopicAlreadyExistsError

KAFKA, TOPIC = "kafka:9092", "farm.telemetry"

admin = KafkaAdminClient(bootstrap_servers=KAFKA)
try:
    admin.create_topics([NewTopic(TOPIC, 3, 1)])
except TopicAlreadyExistsError:
    pass
producer = KafkaProducer(bootstrap_servers=KAFKA)


def on_connect(c, *_):
    c.subscribe("farm/#", qos=1)


def on_message(c, userdata, m):
    producer.send(TOPIC, key=m.topic.split("/")[-1].encode(), value=m.payload)


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect, client.on_message = on_connect, on_message
while True:
    try:
        client.connect("mosquitto", 1883)
        break
    except OSError:
        time.sleep(2)
client.loop_forever()
